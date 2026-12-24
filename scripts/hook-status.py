"""Report hook registration changes and Codex's own trust decisions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading


def fingerprint(hooks):
    return hashlib.sha256(json.dumps(hooks, sort_keys=True).encode()).hexdigest()


def request(server, number, method, params):
    message = {"method": method, "params": params}
    if number:
        message["id"] = number
    print(json.dumps(message), file=server.stdin, flush=True)
    if number:
        for line in server.stdout:
            response = json.loads(line)
            if response.get("id") == number:
                return response["result"]
        raise ValueError("no response")


def inspect_hooks(path, home, codex):
    env = dict(os.environ, HOME=home, USERPROFILE=home, CODEX_HOME=str(path.parent))
    executable = shutil.which(codex)
    if not executable:
        raise ValueError("missing CLI")
    with subprocess.Popen([executable, "app-server", "--stdio"], env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, encoding="utf-8") as server:
        # A missing reply must not block setup on older clients.
        deadline = threading.Timer(10, server.kill)
        deadline.start()
        try:
            request(server, 1, "initialize", {"clientInfo": {"name": "codex-iroha", "version": "1"}})
            request(server, None, "initialized", {})
            data = request(server, 2, "hooks/list", {"cwds": [str(Path.cwd())]})["data"][0]
            return [item for item in data["hooks"] if item.get("sourcePath")
                    and Path(item["sourcePath"]) == path]
        finally:
            server.stdin.close()
            deadline.cancel()
            try:
                server.wait(timeout=2)
            except subprocess.TimeoutExpired:
                server.kill()


def report(hooks, items):
    expected = sum(len(group["hooks"]) for groups in hooks.values() for group in groups)
    if not expected or len(items) != expected:
        raise ValueError("incomplete list")
    disabled = sum(not item["enabled"] for item in items)
    trusted = sum(item["enabled"] and item["trustStatus"] == "trusted" for item in items)
    pending = expected - disabled - trusted
    print(f"フックの状態　信頼済み {trusted} 件、無効 {disabled} 件、要確認 {pending} 件")
    if pending:
        print("Codex の /hooks で内容を確認し、許可するフックだけを信頼してください。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--before")
    parser.add_argument("--home")
    parser.add_argument("--codex", default="codex")
    args = parser.parse_args()
    path = args.path.absolute()
    hooks = json.loads(path.read_text("utf-8-sig")).get("hooks", {}) if path.exists() else {}
    digest = fingerprint(hooks)
    if not args.before:
        print(digest)
        return
    sys.stdout.reconfigure(encoding="utf-8")
    print("フックの登録内容に変更はありません。" if digest == args.before else "フックの登録内容が変わりました。")
    try:
        report(hooks, inspect_hooks(path, args.home, args.codex))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError):
        print("信頼状態を取得できません。Codex の /hooks で確認してください。")


if __name__ == "__main__":
    main()
