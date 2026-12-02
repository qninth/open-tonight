// 五状态截图（封面/对话/上菜/结算/图鉴），供 neon 视觉评审
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
}).listen(8954);
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 2 });
  await p.goto('http://127.0.0.1:8954/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(600);
  await p.screenshot({ path: path.join(__dirname, 'shot_cover.png') });

  const adv = async (i) => {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 9000 });
    await sleep(450);
    await p.evaluate(k => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === -1 || k === undefined ? bs[bs.length - 1] : bs[k]).click(); }, i === undefined ? -1 : i);
    await sleep(450);
  };
  await p.click('#cvStart'); await sleep(700);
  await adv(); await adv(); // s01 收条
  await p.screenshot({ path: path.join(__dirname, 'shot_dialog.png') });
  await adv(); await adv(); // s03 决定
  await p.screenshot({ path: path.join(__dirname, 'shot_decide.png') });
  await adv(0); await adv(); await adv();
  await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); await sleep(900);
  await p.screenshot({ path: path.join(__dirname, 'shot_mg.png') });
  await p.evaluate(() => window.otFinishGame(true)); await sleep(500);
  await adv(); // s05
  await p.evaluate(() => document.getElementById('hudMap').click()); await sleep(900);
  await p.screenshot({ path: path.join(__dirname, 'shot_tree.png') });
  await p.evaluate(() => document.getElementById('mapClose').click()); await sleep(500);

  // 快进到结算：s05 之后走 A/A 路径
  await adv(); await adv(); await adv(); await adv(0); await adv(); await adv();
  await adv(0); await adv(); await adv(); await adv(); await adv(); await adv(0);
  await adv(); await adv(); await adv(); await adv(0);
  await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); await sleep(700);
  await p.evaluate(() => window.otFinishGame(true)); await sleep(600);
  // 一路推到 settle
  for (let i = 0; i < 24; i++) {
    const node = await p.evaluate(() => window.otDebug().node);
    if (node === 'settle') break;
    try { await adv(); } catch (e) { break; }
  }
  await sleep(1200);
  await p.screenshot({ path: path.join(__dirname, 'shot_settle.png') });
  console.log('SHOTS5_DONE');
  await b.close(); srv.close();
})();
