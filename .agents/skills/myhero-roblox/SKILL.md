---
name: myhero-roblox
description: My HEROの別制作Roblox版でStudio MCPの接続確認、LuauのGit管理、無料モデル検査、プレイテストと数値つきの作業ログを扱う。
---

# My HERO Roblox版

実装順とウェブ版ルールは [設計図](../../../docs/ROBLOX_BLUEPRINT.md)。ウェブ版を変更しない。前半は仕組み、後半はBlender素材。費用の発生・本番への公開は自動で進めない。

1. Studioで Assistant → … → Manage MCP Servers → Enable Studio as MCP server → Quick connect → Codex CLI。必要ならクライアントを再起動。緑の接続数に加え、`list_roblox_studios` と対象の `get_studio_state` が応答してから接続済みと記録。Studio版は実際のAbout表示、または動作中の実行ファイルの製品版を採る。
2. Rojo管理対象はLuauファイルを正本にする。Studio MCPで対象Placeを確かめ、テスト用ローカルPlaceで検証。変更差分、端末別の操作結果、再現手順を記録する。
3. 無料素材を本プロジェクトへ直接挿入しない。先にエクスポートで静的検査、またはプラグイン等を無効にした隔離用の空Placeの編集モードで取り込み、実行せず子孫をすべて検査。ルート＋子孫の `Script` / `LocalScript` / `ModuleScript` が0件で、連動パッケージや不明な依存もない場合のみ候補にする。一つでも見つかる、または中身を確認できない場合は採用しない。ID・確認した階層数・スクリプト件数を記録する。
4. 作業ごとに以下へ日付・対象・やったこと・成功／失敗を件数つきで追記する。未実施は0件と書き、合格と混同しない。

## 作業ログ

- 初回方針更新：仕組み→見た目の2段階、実装順5段階を設計図1本に整理。Git管理案1件（Rojo + Git）。Studioの標準配置とMCP起動ファイルを確認したが、この環境で見つからず、インストーラーの実行は拒否された。接続検証成功0件、Studio版未確認、Rojo同期0件、無料素材挿入0件、課金0件。
