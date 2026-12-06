---
name: myhero-headless
description: My HERO をヘッドレスのブラウザで確かめるとき。ゲームの中の変数を読む方法、画面サイズ3つでの確認、ステージを始めて画面を止める手順、重さの測り方、比べる画像の作り方と注意。
---

# ヘッドレスでの確かめ方

Claude Code 時代は、毎回 Playwright の使い捨てスクリプトで確かめていた。その手順をまとめたのが `scripts/mh_probe.js`。
iPhone の実機の代わりにはならない（操作感・音・重さの体感は実機だけ）。

## 道具
- Playwright（Chromium、または `--channel msedge`）。Windows の Edge のヘッドレスで固まるときは `--gpu-off`
- ゲームの変数は IIFE の中にあって外から触れない。**一時コピー**の `var NEW_BGM_ON=…;` の行の直後に
  `window.__M=function(s){return eval(s);};` を差し込んで開き、`__M("式")` で中を読む。本物のファイルには入れない
- localStorage に `yk_seen_story=1` を入れるとオープニングの物語を飛ばせる。画面の (幅/2, 300) をタップして約3.6秒待つとホーム

## 基本の使い方
```
node .agents/skills/myhero-headless/scripts/mh_probe.js --home --eval "JSON.stringify({gs:gs, HERO_K:HERO_K})" --shot tools/out/probe
node .agents/skills/myhero-headless/scripts/mh_probe.js --test --vp 390x674
```
- 画面サイズの既定は 390×699（Safari）・390×674（Instagram の中のブラウザ）・375×548（iPhone SE）。新しい画面や UI は3つとも測る
- 本番（何も付けない）とテスト版（`--test`＝`?test=1`。保存のキーに `tk_` が付く）の両方で、エラー0を確かめる
- 出力の `pageErrors` が空で、終了コード0なら OK

## よく使う式（`--eval` や `--evalfile` に入れる）
ステージ1をルーベルトで始めて、主人公を地面に立たせる：
```js
(function(){ selectedChar='men_0'; fromStageMap=true; selectedStage=1; doStart(); gs='play'; ov.style.display='none';
  for(var f=0;f<30;f++){ p.inv=99; p.x=700; p.y=getGroundY(p.x+pw()/2)-ph(); p.vy=0; p.vx=0; update(); }
  return JSON.stringify({x:p.x, y:p.y, w:pw(), h:ph()}); })()
```
- 画面を止めて同じ絵を撮る：`update=function(){};` にしてから `draw();`（ループが走っていても、状態が変わらない）
- 前の場面の名残を消す：`enms.length=0; pops.length=0;`（敵・頭の上の数字。粒子が写り込んで画像の比較がずれたことがある）
- 敵の配列は `enms`、弾は `bullets`、主人公は `p`、カメラは `cam`、フレーム番号は `fr`
- 関数を一時的に差し替えて測る：IIFE の中の関数宣言は `__M` の中で上書きできる（例：`_frontSword` を包んで剣先の座標を記録した）

## 重さの測り方
- fps はヘッドレスだと ±15% ぶれる。**変えた処理だけを何百回も回して ms で比べる**。変えていない対照も混ぜる（CLAUDE.md §1-22）
```js
(function(){ function bench(){ var t0=performance.now(); for(var i=0;i<200;i++){ fr++; draw(); } ctx.getImageData(0,0,1,1); return (performance.now()-t0)/200; }
  bench(); var a=[]; for(var r=0;r<5;r++) a.push(bench()); a.sort(); return a[2].toFixed(3)+'ms'; })()
```
- 前の版と比べるときは `git show HEAD:game/my_hero.html` を一時ファイルにして、同じ式で測る
- 描画の呼び出し回数は `node tools/render_bg.js`（背景）。上限 121回/フレーム（§1-7）

## 画像で比べるときの注意
- 比べる画像に**中身があるか**（平均の明るさが0や255でないか）を先に確かめる。空どうしの比較は必ず「一致」になる（§1-20）
- `clip()` は `save()`/`restore()` で囲む
- 実機スクショと見比べるときは、実機の大きさ（CSS px）にそろえる
- ユーザーに送る比較画像は、日本語のラベルつき・候補を横に並べる（`myhero-reply` スキル）

## 限界
- iPhone の Safari／Instagram の中のブラウザでの操作・音・重さは、ヘッドレスでは確かめられない。確かめたことと、確かめていないことを分けて報告し、残りは `docs/SPEC.md` §6-2 に書く
- 音（`sndInit`）はユーザーの操作からしか始まらない（iOS の制約）
