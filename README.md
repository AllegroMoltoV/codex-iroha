# codex-iroha

Codex で使用する共通ルール、再利用可能なスキルと、Beads を使ったプロジェクト初期セットアップを配布する個人向けルール集です。

Codex は共通の指示を `$CODEX_HOME/AGENTS.md`、再利用可能な手順を `$HOME/.agents/skills` から読み込みます。このリポジトリは両方をグローバル領域へ導入し、プロジェクトごとの初期設定は配布用の `.prompts/INIT.md` から開始します。

## 使い方

フェーズ 1 では端末を設定します。初回導入とルール更新時に実行します。フェーズ 2 ではプロジェクトごとの初期設定を行います。

### フェーズ 1: グローバルの初回セットアップ

別の配布元が管理する設定やスキルがある場合は、事前にバックアップし、元の配布元の手順で解除してください。macOS では、別の配布元を指すスキルのリンクや、管理対象と確認できない共通ルールが残っているとセットアップが停止します。

1. 本リポジトリを clone する
2. `codex`、`bd`、`jq`、Python 3.8 以降が使えることを確認する
3. `$CODEX_HOME` に非空の `AGENTS.override.md` がないことを確認する
4. clone したディレクトリで、OS に合うセットアップを実行する
5. フックの登録内容の変更と信頼状態を出力で確認する。要確認または取得不能の場合は Codex の `/hooks` で内容を確認し、実行を許可するフックだけを信頼する
6. ルールや設定を変更した場合は新しい Codex セッションで反映を確認する

```powershell
git clone https://github.com/AllegroMoltoV/codex-iroha.git
cd codex-iroha
pwsh -NoProfile -File scripts/setup-beads.ps1
```

macOS では PowerShell を追加せず、POSIX シェル版を使います。スキルはリポジトリへのシンボリックリンクで配置します。共通ルールは、PC 固有ルールがなければリンク、あれば結合した通常ファイルとして配置します。

```bash
git clone https://github.com/AllegroMoltoV/codex-iroha.git
cd codex-iroha
bash scripts/setup-beads.sh
```

セットアップは、共通ルール、「内容物」に示すスキル、Auto-review、Beads の Codex 統合、規約フック、記録漏れ通知フックをグローバル領域へ導入します。既存の Codex 設定は先にバックアップします。`bd`、`jq`、Python は導入しません。見つからない場合は変更前に中止します。

非空の `$CODEX_HOME/AGENTS.override.md` がある場合、Codex は同じ階層の `AGENTS.md` を読み込みません。セットアップは無効な導入を成功扱いにせず、設定変更前に停止します。override の内容を共通ルールへ統合する、または一時的に退避してから再実行してください。0 バイトの override は Codex が読み飛ばすため停止対象ではありません。

### PC 固有ルールの追加

この PC だけで使うルールが必要な場合は、`$CODEX_HOME/AGENTS.local.md` を UTF-8 で作成します。`CODEX_HOME` が未設定の場合は `~/.codex/AGENTS.local.md` です。リポジトリの共通原本や生成済みの `AGENTS.md` へ個人のルールを直接追記せず、この原本を編集してください。

```markdown
# AGENTS.local.md

このPCでのみ使用するルールを記載します。
```

作成・変更後は、フェーズ 1 と同じ OS 別セットアップを実行し、新しい Codex セッションを開始します。Windows でも macOS でも、共通ルールの後ろに PC 固有ルールを追加して `$CODEX_HOME/AGENTS.md` へ配置します。既存の `AGENTS.local.md` の内容は変更しません。別の PC で使い始める場合も、同じ場所へ必要な原本を置いて標準セットアップを実行します。

PC 固有ルールを解除する場合は、`AGENTS.local.md` を空にする、または別名へ退避してから同じセットアップを再実行します。共通ルールだけの状態へ戻ります。

`AGENTS.local.md` はこのリポジトリのセットアップが読む原本であり、Codex が標準で自動検出する名前ではありません。Codex は配置済みの `AGENTS.md` を読みます。`AGENTS.override.md` は同じ階層の `AGENTS.md` を置き換えるため、追加ルールの保存先には使いません。詳細は [OpenAI の読込み仕様](https://developers.openai.com/ja-JP/docs/agent-configuration/agents-md) を参照してください。

### フェーズ 2: プロジェクトのセットアップ

1. プロジェクト用のディレクトリを作る
2. 本リポジトリの `.prompts/INIT.md` を、プロジェクトの `.prompts/INIT.md` へコピーする
3. コピーした INIT に要件、前提条件と制約、完了条件を書く
4. そのプロジェクトで Codex を起動し、`$project-bootstrap を使って .prompts/INIT.md を実行してください`と依頼する

依頼文または端末の規則で配布元の `.prompts/INIT.md` を指定済みなら、手順 2 と 3 を省略できます。手順 4 で `$project-bootstrap` を指定し、要件、前提条件と制約、完了条件を添えて初期設定を依頼してください。対象の INIT があれば優先し、読み取りに失敗した場合は停止します。対象に INIT がない場合だけ、配布原本から項目と手順を読み、プロジェクト固有の情報を依頼文から取得します。

`$project-bootstrap` が Git、除外設定、作業用ディレクトリ、文書索引、Beads を初期設定します。調査レポートと保存用ログは `.reports/`、索引は `.reports/INDEX.md` に置きます。書込み前に実際の Git 除外を確認します。既存プロジェクトの追跡済みレポートは、内容を保全してから追跡を外す必要があります。その後、要件に関係する現状を調査し、計画が必要な作業、複数セッションへまたがる作業、依存関係、ブロッカー、後続課題を Beads へ登録します。暗黙起動は無効です。スキル名の引用、質問、INIT 内の記載だけでは初期設定を行いません。

`workspace-write` でも `.git/info/exclude` が保護される場合があります。その場合、Codex は対象プロジェクトと bootstrap コマンドに限定して権限昇格を求めます。拒否された場合は除外設定を未完了として報告し、サンドボックス全体を無効にしません。

共通 `AGENTS.md` と INIT をプロジェクトの初期設定で生成しません。共通ルールをグローバル領域から読み込み、既存の INIT と配布原本を変更せずに使います。

## 内容物

| パス | 内容 |
|---|---|
| `rules/AGENTS.md` | グローバルへ導入する共通ルールの原本 |
| `.prompts/INIT.md` | プロジェクトへコピーして使う要件シート。未配置時は指定した配布原本の項目と手順を参照できる |
| `skills/project-bootstrap/` | INIT から呼び出すプロジェクト初期セットアップスキル |
| `skills/japanese-technical-writing/` | README、設計書、報告書などの日本語技術文書を作成、改稿するスキル |
| `skills/technical-blog-writing/` | 技術ブログの執筆戦略、初稿、改稿、校正に使うスキル |
| [`skills/github-issues/`](skills/github-issues/SKILL.md) | GitHub 公式版を改変した独立スキル。Issue の調査・起票・更新・完了判定、ラベルと課題間の関係を扱う。公式版の別途導入は不要 |
| `skills/project-terminology/` | 正式名称の決定、概念の命名・改名、同義語の整理、文書や画面での用語の使用 |
| `skills/ui-writing/` | 画面、ボタン、メニュー、通知、エラー、入力欄の文言や文案を作成・変更するときに使う |
| `skills/documentation/` | README、仕様書、設計書、操作手順の作成・更新、docs の整理、実装と文書の不一致を扱う |
| `skills/decision-recording/` | 製品の決定や暫定値を記録するとき、試行終了や期限到達時、未決事項のある作業の再開時に使う |
| [`skills/orchestrator/`](skills/orchestrator/SKILL.md) | 許可されたサブエージェントへの委譲、並列作業、結果の検証と再開に使う |
| `skills/project-planning/` | 計画の作成・保存、反証、手順の見直し、承認に使うスキル |
| `skills/software-test/` | シナリオテストと体験評価の分担、テストの対象、アクセス権限、フィクスチャ、テストランナー移行の検証 |
| `scripts/setup-beads.ps1` | 共通ルール、スキル、Beads 統合、通知フックの導入 |
| `scripts/setup-beads.sh` | macOS 向けの標準セットアップ。PC 固有ルールの結合にも対応 |
| `scripts/setup-local-rules.sh` | macOS 標準セットアップから呼ぶルール結合処理 |
| `scripts/hooks/` | コマンド規約、Markdown 表記の検査と公式 Beads フックの呼出し |
| `scripts/manage-hooks.py` | 両 OS で共通のフック登録・解除 |
| `scripts/beads-stop-nudge.sh` | macOS 向けの記録漏れ通知フック |
| `scripts/teardown-beads.ps1` | 管理要素の削除または導入前バックアップの復元 |
| `scripts/verify-beads.ps1` | 一時的な利用者領域を使う隔離検証 |
| `exclude` | 対象プロジェクトの `.git/info/exclude` へ追加する設定 |

GitHub Issue の文案作成には `$github-issues` を使えます。例えば「このログを根拠に調査用 Issue の文案を作成してください」と依頼します。既存の同名スキルを別途導入済みの場合は、上書きを防ぐためにセットアップを中止します。

## 規約フック

セットアップでは `hooks.json` の登録内容を前後で比較し、[Codex App Server](https://developers.openai.com/codex/app-server/) の `hooks/list` で同ファイルの信頼状態を照会します。登録内容が同じでも信頼済みとは限りません。信頼済みの定義に再承認は不要です。セットアップは自動で信頼を付与しません。登録先のスクリプト本体の変更も更新時に確認してください。

標準セットアップが `PreToolUse` の `Bash` と `PostToolUse` の `apply_patch` に検査を登録します。フックを信頼した新しい Codex セッションから有効です。[Codex のフック仕様](https://learn.chatgpt.com/docs/hooks)

- コマンドガードは、先頭の単純な `git -C` と `cd <dir> &&` を実行前に止め、実行ツールの作業ディレクトリ指定を案内します。文字列引数をコマンドとして扱いません。後続コマンド、コマンド置換、複雑なシェル構文は文章の規則で確認します。
- Markdown 検査は `docs/`、`rules/`、`skills/` とルートの README、CONTRIBUTING、CHANGELOG、DESIGN、ARCHITECTURE、SPEC、PLAN 系の `.md` を対象にします。`apply_patch` で追加した行と編集後の文書を照合し、本文の全角かっこ、全角コロン、日本語に隣接するダブルクオートを通知します。編集成功結果を維持するため、終了コード 0 と追加コンテキストを返します。
- `.appendix/BLOGS/` 配下の `*-draft.md` では、記号に加えてブログ専用の語とひらがな表記を検査します。対象語と手動で確認する語を [技術ブログ執筆スキル](skills/technical-blog-writing/SKILL.md#語と表記) に記載しています。
- コードフェンス、インラインコード、字下げコード、フロントマター、引用ブロック、ブログ原稿以外の隠しディレクトリ内の文書、作業領域外、対応箇所を一意に特定できない編集は検査しません。`.prompts/` の文案も対象外です。フックの範囲外にある文書とシェル経由の編集にも、適用対象の文章規則は引き続き適用します。

Python の実行ファイル名が異なる場合、macOS では `PYTHON_COMMAND`、PowerShell では `-PythonCommand` で指定できます。未導入の場合は設定変更前に停止します。既存フックを保持し、管理対象だけを更新します。PowerShell 版の通常取り消しでは規約フックの登録を解除し、配置後に変更されていないスクリプトだけを削除します。

Beads の公式フックを呼ぶ子プロセスでは、`BD_NO_GIT_OPS` が未設定の場合だけ `false` を設定します。明示済みの値と公式の出力・終了状態を保持します。公式統合のコンテキスト注入と圧縮対応は再実装しません。この既定値はフックの子プロセスだけに適用し、通常のシェルで実行する `bd` の設定は変更しません。プロジェクトの初期セットアップでは従来どおり `bd config set no-git-ops false` を実行します。コミットと push の承認条件は共通ルールに従います。

### 永続メモリの読み落とし対策

セッションの開始・再開時と圧縮後の最初の入力時に、Codex が [共通ルール](rules/AGENTS.md#永続メモリの読み直し) に従ってメモリの欠落を確認します。通常の入力ごとに DB を読み直す処理はありません。

- Codex が出力を省略した場合、保存された全文を読みます。Beads 自身が省略した本文や DB の読み取り失敗で届かなかった本文は、対象プロジェクトの DB から再取得します。
- 制約を確認できない場合、Codex は影響する変更や外部送信を保留し、未確認の範囲を報告します。
- この対策はモデルへの指示です。通知のない欠落の検出や処理の強制停止を保証しません。フックの出力上限と利用者の設定を維持します。

既存環境にはフェーズ 1 のセットアップを再実行し、新しいセッションで反映してください。

## 補足

本リポジトリの更新直後に初回と同じ OS 別セットアップを実行し、新しい Codex セッションを開始してください。macOS で共通ルールをリンクしている場合、`git pull` で共通ルールが更新されても、新しいスキルのリンクはセットアップまで作成されません。PC 固有ルールがある場合も、生成済みの `AGENTS.md` を更新するためにセットアップが必要です。

Windows:

```powershell
git pull --ff-only
pwsh -NoProfile -File scripts/setup-beads.ps1
```

macOS:

```bash
git pull --ff-only
bash scripts/setup-beads.sh
```

PowerShell 版は、導入後に出力の `AGENTS.md` やスキルが直接変更されていれば、上書きせず中止します。macOS 版も管理対象と確認できない `AGENTS.md` を上書きしません。生成済みファイルではなく、共通原本または PC 固有原本を編集してください。pull が未コミット変更のために停止した場合は、その変更を保全し、採用する内容を決めてから統合します。

`approval_policy` が未設定なら `on-request`、`approvals_reviewer` が未設定なら `auto_review` を利用者の `config.toml` へ追加します。既存値は上書きせず、Auto-review が有効にならない可能性を警告します。設定は新しい Codex セッションから有効です。Auto-review は承認対象の操作を別の審査エージェントへ送り、追加のモデル呼び出しを使います。高危険度操作、組織の管理方針、プロジェクト固有設定、サンドボックスの保護範囲を上書きする機能ではありません。

計画、引き継ぎ、作業記憶は Beads に集約します。複数セッションへまたがる作業では、親課題に現在の計画と決定事項、各課題に現在地を記録します。継続して必要な知見は `bd remember` に保存します。確定、仮決め、未決定と、確定させる条件・時点・判断主体を区別します。相談は会話内で行い、合意の内容と理由は Codex が記録します。Claude Code の auto memory、Codex の `AGENTS.md`、`.prompts/PLANS` や `.prompts/DISCUSSIONS` へ同じ情報を重複して保存しません。

このリポジトリも Beads で管理します。`.beads-optout` は置かず、計画、実行状態、ブロッカーを Beads に記録します。`.beads/` は進捗データを含むため、取り消し処理や一時ファイル削除の対象にしません。

Windows の通常の取り消しでは共通ルールと Codex 設定を残し、Beads 統合と規約・通知フックを解除します。スキルの扱いを次に示します。

| 操作 | 対象スキル |
|---|---|
| 通常の取り消しで削除 | `project-bootstrap`、`technical-blog-writing`、`software-test` |
| 通常の取り消しで残し、`-Restore` で追加削除 | `project-planning`、`japanese-technical-writing`、`github-issues`、`project-terminology`、`ui-writing`、`documentation`、`decision-recording`、`orchestrator` |

配布スキルの削除対象を管理記録と内容が一致するものに限ります。

```powershell
pwsh -NoProfile -File scripts/teardown-beads.ps1
```

導入前の `AGENTS.md`、`hooks.json`、`config.toml` を復元する場合は `-Restore` を付けます。セットアップ後に加えた変更も失われるため注意してください。

```powershell
pwsh -NoProfile -File scripts/teardown-beads.ps1 -Restore
```

Git 管理下の `.prompts/INIT.md` だけを更新します。計画と合意は Beads に記録し、調査報告と保存用ログは除外済みの `.reports/` に置き、`.reports/INDEX.md` に所在を記録します。個人用または公開前の資料は `.appendix`、生の実行ログは `.logs` に置きます。公開用の `.prompts` 配下へ混在させません。

`.prompts/DRAFT/` の文案、`.tmp/` の一時ファイル、`.logs/` のログは、各ディレクトリ直下にフラットに置きます。ファイル名の接頭辞は `yyyymmddnn` とし、同じ日付・同じディレクトリ内で `nn` を `01` から順に増やします。

Windows では PowerShell 7 以降を、macOS では POSIX シェルを使います。セットアップスクリプトは `codex`、`bd`、`jq`、Python 3.8 以降の存在を確認します。

## 開発時の検証

```powershell
pwsh -NoProfile -File tests/run.ps1
pwsh -NoProfile -File scripts/verify-beads.ps1
```

macOS 向けの標準セットアップは次で検証できます。

```bash
bash tests/ShellSetup.Tests.sh
python3 -B -m unittest discover -s tests -p 'test_*.py'
```

隔離検証は一時的な `HOME` と `CODEX_HOME` を使い、実際のグローバル環境を変更しません。PowerShell のテストは PowerShell 7 が必要です。ルールの結合、PC 固有原本の保持、既存設定の保持を検証します。

## 旧版からの移行

`python scripts/detect-legacy.py --target <対象ディレクトリ>` で旧配置を調べます。ルート、`docs/`、`.prompts/` の直下にある Markdown の旧パス参照と、引き継ぎ内容が残る可能性のある `handoff.md` も表示します。ファイルは変更しません。履歴や例示も検出するため、該当行を確認してください。

文案を新しく作る場所は `.prompts/DRAFTS/` です。旧 `.prompts/DRAFT/` の既存ファイルを一括改名しません。`docs/reports/` と `docs/logs/` の内容を保全し、Git の除外を確認してから保存用の資料を `.reports/`、生ログを `.logs/` に移します。引き継ぎ内容を Beads の課題と永続メモリへ振り分け、移行を確認してから参照先を残します。

## ライセンス

MIT License です。詳細は [LICENSE](LICENSE) を参照してください。

## 更新履歴

各版の詳細は [リリース](https://github.com/AllegroMoltoV/codex-iroha/releases) を参照してください。

| バージョン | 日付 | 内容 |
|---|---|---|
| v1.30.0 | 2026-12-24 | 依頼者への相談と委譲の規則を更新し、`orchestrator` とフックの状態表示を追加 |
| v1.28.1 | 2026-12-22 | Codex 向けルールとスキルを公開。テスト用の仮名に架空の名前を使う規則を採用 |
