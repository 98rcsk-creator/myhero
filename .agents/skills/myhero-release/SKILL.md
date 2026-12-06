---
name: myhero-release
description: My HERO の変更をコミットして公開するとき。出荷前ゲート・コミットの書き方・PR とマージ・マージ後の照合・公開ページの確認・ユーザーへの URL の渡し方。
---

# コミットから公開・報告まで

正本は `CLAUDE.md` §3（コミット前ゲート）・§6（文書の鮮度）・§8（git 運用）・§9-10（リンクの渡し方）、`docs/DEPLOY.md`。

## 前提
- 公開は GitHub Pages。**main のルート直下の `index.html`** が本番。開発の本体は `game/my_hero.html` で、公開のときに `cp game/my_hero.html index.html` で同じにする（CI が `cmp` で照合する）
- 別ページ：`test/ta3d.html`（500m走。元は `docs/assets_src/ta3d_rubert/ta3d.src.html` → `build.py` で組み立てる。直接直さない）、`test/tamaire.html`（玉入れ・テスト版だけ）、`test/myhero_3d.html`・`test/myhero_25d.html`（3D試作）
- 作業ブランチ（`codex/...`）→ PR → マージ。承認された範囲なら、ゲート・push・PR・マージ・公開確認まで AI が行う（CLAUDE.md §8-1）。**削除・公開設定の変更・3D化は別の承認**
- Windows では改行を LF のまま扱う（このリポジトリだけ `core.autocrlf=false`）。CRLF になると `cmp` とバイト照合が全部ずれる

## 1. コミットの前
1. **1コミット＝1テーマ**。版を進めるときはメッセージの先頭を `vNNN: …` にする
2. `docs/SPEC.md` の該当箇所（§6-2 の未確認リストなど）を**同じコミットで**更新する
3. ゲート（**パイプを挟まずに**、終了コードで止める。`| tail` を付けない＝CLAUDE.md §3-7）
   ```
   node tools/check.js game/my_hero.html
   cp game/my_hero.html index.html
   node tools/check.js index.html
   node tools/render_bg.js        # 背景を触ったときだけ
   ```
4. **容量の増減はコミットの前に測る**（`wc -c`）。説明文に書いた数字と実際が違うことが3回あった
5. 撤去したときは、関連する名前の grep が0件か確かめる（base64 の中は除く）
6. 加工した画像を入れるときは、**加工前の画像も同じコミットで残す**（`docs/assets_src/…`。§1-17）
7. Python の `__pycache__/` は `.gitignore` 済み。生成物（`tools/out/` など）を入れない

## 2. コミットの説明文
```
vNNN: 何をしたか（1行・ふつうの漢字かな交じり）

ユーザー「（依頼の言葉）」→（見本を見て）「（承認の言葉）」

- 変えたこと（数値つき）
- 追加・変更した名前（関数・変数・CSS クラス）
- ファイル +N バイト（理由）
- 未確認：実機で見てほしいこと（SPEC §6-2）
```
行番号は書かない（§0-4）。モデル名・個人情報・鍵は書かない。

## 3. PR とマージ
1. 作業ブランチに push → PR（タイトルに版、本文に変更・サイズ・確認したこと）
2. CI（`check`）が通ったのを確かめる
3. マージは **PR の head のコミットを指定して**行う（GitHub は PR を作った時点の head でマージすることがある）
4. **マージのあとで必ず照合**（取りこぼしが4回あった。§8-2）
   ```
   git fetch origin main
   git log --oneline origin/main..HEAD     # 空であること
   git show origin/main:index.html | grep -c 今回の名前   # 中身が入っているか
   ```
   空でなければ、そのコミットは届いていない → 新しい PR を立て直す（PR の説明文を直しても防げない）
5. PR を作ったあとに追加で push したら、その PR は信用しない（上の照合をやり直す）

## 4. 公開の確認と URL
1. 1〜2分待って `sh tools/relink.sh` が 🟢 になるまで確認する（未マージなし・HTTP 200・公開/main/手元のバイト数が一致）
   - Windows：Git 付属の `usr/bin/sh.exe` を使う。PowerShell からは、そのプロセスだけ PATH に Git の `usr\bin` と `ucrt64\bin` を足す（手順は `docs/HANDOFF_CODEX.md` §1）
   - バイト数の一致は中身の一致の証明ではない。大事な公開では SHA-256 も比べる
2. ユーザーに渡す URL（**コードブロックに入れない・地の文**。マージ前の URL は渡さない）
   - 本番：`https://98rcsk-creator.github.io/myhero/index.html?t=MMDDHHMM`
   - テスト版：`https://98rcsk-creator.github.io/myhero/index.html?test=1&t=MMDDHHMM`
   - 別ページ（500m走など）は、そのページの URL を同じ形で
3. 報告には「実機で見てほしいこと」を、どの画面で・何を・どうなっていれば OK か、の形で書く（`myhero-reply` スキル）

## やらないこと
- ゲートの結果をパイプで潰す（`… | tail -1 && git commit`）
- 他人（Claude 時代）のブランチを消す・書きかえる。`claude/my-hero-project-setup-hjvwof` は残す（ユーザー指定）
- 既存のタグを強制で上書きする
- 公開設定（Pages）を変える（別の承認が要る）
- 実機で見ていないものを「直った」と報告する
