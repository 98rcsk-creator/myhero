---
name: myhero-3d
description: My HERO Roblox版のBlender制作、モデルの検品、資料との比較に使う。ゲームの仕組みやStudio操作はmyhero-robloxを使う。
---

# My HEROの造形

- **仕組み段階**：仮形状や検査済みの無料素材で遊びを固める。プログラムによる仮形状も可。見た目を理由に仕組みの検証を止めない。
- **見た目段階**：キャラ・小物はBlender（MCP for Blender）で制作。元絵と同じ姿勢・角度で形と質感を比較してから、Robloxで画面内の大きさ・照明・動作を確認する。特定のAIサービスを制作方式に固定しない。料金が発生する場合は先に確認する。
- 編集元のblendと参照原本を残す。手編集したblendを生成スクリプトで上書きしない。GLBの検品は `scripts/glbinfo.py`、方向別レンダーは `scripts/render_turn.py`、比較画像は `scripts/compare_sheet.py`。
- 見た目比較ではモデル以外の条件をそろえる。`REFERENCE SCULPT 03` と `PROTOTYPE 05` のモデルは同じ。正面・拡大・3方向照明が比較画面の印象に効いている。形状差と描画差を分ける。
- ウェブ版と旧3D試作は保全する。実プレイの当たり判定は仮モデルと完成モデルの両方で確認する（CLAUDE.md §1-25）。
