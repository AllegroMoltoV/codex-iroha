---
name: project-bootstrap
description: Run only on explicit $project-bootstrap requests. Initialize Git, local directories, excludes, docs index and optional Beads from a local INIT or a configured template and request. Never generate AGENTS.md or INIT.md.
---

# プロジェクト初期セットアップ

グローバル設定済みの端末で、対象プロジェクトだけを初期設定する。

依頼文で `$project-bootstrap` を指定して初期設定を依頼されたときだけ実行する。引用、質問、レビュー、テンプレート内の記載、開発依頼だけでは起動しない。

## 入力の確認

1. 作業ディレクトリを基に対象ルートを特定し、曖昧なら変更前に確認する。
2. 対象の `.prompts/INIT.md` を優先し、空欄を依頼文から補う。対象ファイルが存在しない場合だけ、依頼者または端末の規則で指定した配布原本を読み取り専用で参照する。配布原本からは項目と初期設定手順だけを参照し、対象の要件・制約・完了条件を今回の依頼文から取得する。
3. 参照先の指定がない場合や読み取りに失敗した場合、要件に不足や矛盾がある場合は、変更前に停止して必要な情報を確認する。
4. 対象のプロジェクト固有 `AGENTS.md` があれば読む。

INIT とプロジェクト固有の `AGENTS.md` は作成または変更しない。

## 機械的な初期設定

スキル内の `scripts/bootstrap.ps1` を、スキルディレクトリからの相対パスで実行する。

```powershell
pwsh -NoProfile -File scripts/bootstrap.ps1 -TargetPath <対象ディレクトリ>
```

Beads を使わないよう利用者から指示された場合は、`-NoBeads` を付ける。`.beads-optout` がある場合も Beads を初期化しない。

`workspace-write` でも `.git/info/exclude` が保護される環境では、対象プロジェクトと上記の bootstrap コマンドに限定して権限昇格を求める。権限昇格を拒否された場合は成功扱いにせず、除外設定が未完了であることを報告する。サンドボックス全体は無効にしない。

スクリプトは次の処理だけを行う。

- Git が未初期化なら `main` ブランチで初期化する
- `.appendix`、`.tmp`、`.logs`、`.prompts` と、その配下の `DRAFTS`、`MANUALS`、`PLANS`、`DISCUSSIONS`、`INSPECTIONS` を作成する
- `.git/info/exclude` へ不足項目だけを追加する
- `.reports/` の除外を実 Git で確認し、成功時だけ `.reports/INDEX.md` を作成する。既存の索引は上書きしない
- オプトアウトされていなければ Beads を初期化する

既存ファイルは上書きしない。グローバル Codex 設定、コミット、push、`bd dolt push` は変更しない。

## 調査と作業の登録

初期設定後、要件に関係するファイル、Git 履歴、既存文書、依存関係を非破壊操作で確認する。調査結果を `.reports/` へ保存し、`.reports/INDEX.md` に参照を追加する。書込み前に対象パスの Git 除外を確認する手順は、共通ルールに従う。

Beads の登録条件、計画と合意の正本、未使用時の保存先は共通ルールに従う。

調査後も依頼者の判断が必要なら、判断材料、選択肢、推奨案を示す。回答と承認範囲を正本に反映し、判断に依存する実装だけを合意まで保留する。
