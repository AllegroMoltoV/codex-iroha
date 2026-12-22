"""Run explicitly with python tests/test_beads_memory.py and a real bd CLI."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import uuid


HOOK = Path(__file__).resolve().parents[1] / "scripts/hooks/beads-hook.py"


@unittest.skipUnless(__name__ == "__main__", "Explicit integration run only")
class MemoryRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        home = root / "home"
        cls.repo = root / "sample"
        home.mkdir()
        cls.repo.mkdir()
        # Do not inherit database overrides, hook state or a parent Git workspace.
        cls.env = {k: os.environ[k] for k in (
            "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC"
        ) if k in os.environ}
        cls.env.update(
            HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
            XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local"),
            XDG_CACHE_HOME=str(home / ".cache"), XDG_STATE_HOME=str(home / ".state"),
            APPDATA=str(home / "roaming"), LOCALAPPDATA=str(home / "local"),
            TEMP=str(root), TMP=str(root), TMPDIR=str(root),
            GIT_CEILING_DIRECTORIES=str(root), GIT_CONFIG_NOSYSTEM="1",
            PYTHONUTF8="1",
        )
        cls.call("git", "init", "-b", "main")
        cls.call("bd", "init", "--stealth", "--skip-agents", "--non-interactive")
        location = json.loads(cls.call("bd", "where", "--json").stdout)
        if Path(location["path"]).resolve() != cls.repo / ".beads":
            raise RuntimeError("Unexpected Beads workspace")
        cls.empty = cls.memories()
        # Keep the long record within the argument limit on Windows.
        cls.records = {
            "first": "FIRST_MARK",
            "middle": "START_MARK " + "sample " * 900 + "CENTER_MARK "
                      + "sample " * 900 + "END_MARK",
            "last": "LAST_MARK",
        }
        for key, value in cls.records.items():
            cls.call("bd", "remember", value, "--key", key)

    @classmethod
    def call(cls, *args, payload=None, check=True):
        result = subprocess.run(
            args, cwd=cls.repo, env=cls.env, text=True, encoding="utf-8",
            input=json.dumps(payload) if payload else "", capture_output=True, timeout=90,
        )
        if check and result.returncode:
            raise RuntimeError(result.stderr or result.stdout)
        return result

    @classmethod
    def memories(cls):
        data = json.loads(cls.call("bd", "memories", "--json", "--readonly", "--sandbox").stdout)
        del data["schema_version"]
        return data

    def hook(self, event):
        payload = dict(hook_event_name=event, session_id=self.session, cwd=str(self.repo),
                       source="startup", trigger="auto", prompt="sample")
        out = self.call(sys.executable, str(HOOK), event, payload=payload).stdout
        return json.loads(out or "{}").get("hookSpecificOutput", {}).get("additionalContext", "")

    def setUp(self):
        self.session = str(uuid.uuid4())

    def test_partial_prime_does_not_limit_recovery(self):
        self.assertEqual(self.empty, {})
        for flag, limit in (("--max-memories", "1"), ("--max-memory-chars", "256")):
            with self.subTest(flag=flag):
                output = self.call("bd", "prime", "--memories-only", flag, limit,
                                   "--readonly", "--sandbox").stdout
                # A silent omission would leave no signal to fetch the full list.
                self.assertIn(flag.lstrip("-"), output)
                if flag == "--max-memories":
                    self.assertEqual(sum(v in output for v in self.records.values()), int(limit))
                else:
                    self.assertNotIn("CENTER_MARK", output)
                self.assertEqual(self.memories(), self.records)
        record = json.loads(self.call("bd", "recall", "middle", "--json",
                                      "--readonly", "--sandbox").stdout)
        self.assertTrue(record["found"])
        self.assertEqual(record["value"], self.records["middle"])

    def test_start_and_first_input_after_compaction(self):
        for event, inject in (
            ("SessionStart", True), ("UserPromptSubmit", False),
            ("PreCompact", False), ("PostCompact", False),
            ("UserPromptSubmit", True), ("UserPromptSubmit", False),
        ):
            output = self.hook(event)
            for body in self.records.values():
                self.assertEqual(body in output, inject, event)

    @unittest.skipUnless(os.name == "nt", "Windows exclusive file access")
    def test_inaccessible_database_is_not_an_empty_list(self):
        import ctypes
        from ctypes import wintypes

        db = self.repo / ".beads/embeddeddolt"
        manifest, = db.glob("*/.dolt/noms/manifest")
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateFileW.restype = wintypes.HANDLE
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        # OPEN_EXISTING with no sharing denies reads without modifying the database.
        handle = kernel.CreateFileW(str(manifest), 0x80000000, 0, None, 3, 0, None)
        if handle == wintypes.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            warning = self.hook("SessionStart")
            self.assertNotIn("CENTER_MARK", warning)
            self.assertRegex(warning.lower(), r"unavailable|not injected|failed to open")
            blocked = self.call("bd", "memories", "--json", "--readonly", "--sandbox", check=False)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertTrue(blocked.stderr.strip())
        finally:
            kernel.CloseHandle(handle)
        self.assertEqual(self.memories(), self.records)


if __name__ == "__main__":
    unittest.main()
