#!/usr/bin/env node
// My HERO をヘッドレスのブラウザで開いて、エラー・画面・中の値を確かめる（Claude Code 時代の確認手順をまとめたもの）。
//
// 使い方（リポジトリのいちばん上で）:
//   node .agents/skills/myhero-headless/scripts/mh_probe.js [オプション]
//
// オプション:
//   --page <パス>      開くページ（既定 game/my_hero.html）
//   --test             URL に ?test=1 を付ける（テスト版）
//   --vp <幅x高さ,...> 画面サイズ（既定 390x699,390x674,375x548 ＝ Safari・Instagram・iPhone SE）
//   --home             オープニングをタップで進めて、ホームまで行く（約3.6秒待つ）
//   --eval <JS>        ゲームの中（IIFE の中）で実行する式。結果を JSON で出す。例: --eval "HERO_K"
//   --evalfile <パス>  --eval の代わりに、ファイルに書いた式を使う
//   --shot <フォルダ>  各画面サイズのスクショを保存する（ファイル名は半角英数字）
//   --wait <ミリ秒>    読み込み後の待ち時間（既定 1200）
//   --channel <名前>   ブラウザの種類（例: msedge。既定は Playwright の Chromium）
//   --gpu-off          GPU を使わない（Windows の Edge でヘッドレスが固まるとき）
//
// しくみ:
//   ゲームの変数は IIFE の中にあって外から触れないので、一時コピーの `var NEW_BGM_ON=...;` の行の直後に
//   `window.__M=function(s){return eval(s);};` を差し込んで開く。一時コピーは元のページと同じフォルダに作り、終わったら消す。
//   本物のファイルは変えない（このフックを本番に入れないこと）。
//   localStorage に yk_seen_story=1 を入れてオープニングの物語を飛ばす。
//
// Playwright の入れ方: `npm i -D playwright`（どこか作業用のフォルダで）→ `npx playwright install chromium`。
//   PLAYWRIGHT_PATH にモジュールの場所を入れておけば、そこから読む。
'use strict';
const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const tries = [process.env.PLAYWRIGHT_PATH, 'playwright', '/opt/node22/lib/node_modules/playwright'].filter(Boolean);
  for (const t of tries) { try { return require(t); } catch (e) { /* 次を試す */ } }
  console.error('Playwright が見つからない。`npm i -D playwright` で入れるか、PLAYWRIGHT_PATH を設定する');
  process.exit(2);
}

function parseArgs(argv) {
  const o = { page: 'game/my_hero.html', test: false, vp: '390x699,390x674,375x548', home: false, evalSrc: null, shot: null, wait: 1200, channel: null, gpuOff: false };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i], v = () => argv[++i];
    if (a === '--page') o.page = v();
    else if (a === '--test') o.test = true;
    else if (a === '--vp') o.vp = v();
    else if (a === '--home') o.home = true;
    else if (a === '--eval') o.evalSrc = v();
    else if (a === '--evalfile') o.evalSrc = fs.readFileSync(v(), 'utf8');
    else if (a === '--shot') o.shot = v();
    else if (a === '--wait') o.wait = parseInt(v(), 10);
    else if (a === '--channel') o.channel = v();
    else if (a === '--gpu-off') o.gpuOff = true;
    else { console.error('知らないオプション: ' + a); process.exit(2); }
  }
  return o;
}

(async () => {
  const o = parseArgs(process.argv);
  const src = path.resolve(o.page);
  if (!fs.existsSync(src)) { console.error('ページがない: ' + src); process.exit(2); }
  let html = fs.readFileSync(src, 'utf8');
  const m = /var NEW_BGM_ON=[^\n]*;/.exec(html);
  let hooked = false;
  if (m) { const i = html.indexOf('\n', m.index + m[0].length); html = html.slice(0, i) + '\nwindow.__M=function(s){return eval(s);};' + html.slice(i); hooked = true; }
  const tmp = path.join(path.dirname(src), '.mh_probe_' + process.pid + '.html');
  fs.writeFileSync(tmp, html);
  const { chromium } = loadPlaywright();
  const args = o.gpuOff ? ['--disable-gpu'] : [];
  const browser = await chromium.launch(o.channel ? { channel: o.channel, args } : { args });
  const url = 'file://' + tmp.replace(/\\/g, '/') + (o.test ? '?test=1' : '');
  const out = [];
  try {
    for (const vp of o.vp.split(',')) {
      const [w, h] = vp.split('x').map(Number);
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: true });
      const page = await ctx.newPage();
      const errs = [];
      page.on('pageerror', e => errs.push(e.message));
      await page.goto(url);
      await page.evaluate(() => { try { localStorage.setItem('yk_seen_story', '1'); localStorage.setItem('tk_yk_seen_story', '1'); } catch (e) {} });
      await page.goto(url);
      await page.waitForTimeout(o.wait);
      if (o.home) { await page.mouse.click(Math.round(w / 2), 300); await page.waitForTimeout(3600); }
      let result = null;
      if (o.evalSrc) {
        if (!hooked) result = '（このページには __M フックを入れられない。--eval は本編用）';
        else {
          try { result = await page.evaluate(s => window.__M(s), o.evalSrc); }
          catch (e) { result = 'エラー: ' + e.message.split('\n')[0]; }
        }
      }
      let shotPath = null;
      if (o.shot) { fs.mkdirSync(o.shot, { recursive: true }); shotPath = path.join(o.shot, 'probe_' + w + 'x' + h + (o.test ? '_test' : '') + '.png'); await page.screenshot({ path: shotPath }); }
      out.push({ viewport: vp, mode: o.test ? 'test' : 'production', pageErrors: errs, result, screenshot: shotPath });
      await ctx.close();
    }
  } finally {
    await browser.close();
    fs.unlinkSync(tmp);
  }
  console.log(JSON.stringify(out, null, 2));
  process.exit(out.some(r => r.pageErrors.length) ? 1 : 0);
})();
