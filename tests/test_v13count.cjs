// 回归：回溯重选后 Figur 图鉴计数仍 ≤3/3（曾出现 4/3）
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
}).listen(8953);
const fails = [];
const assert = (c, m) => { if (!c) fails.push(m); };
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  p.on('pageerror', e => { fails.push(String(e)); console.log('PAGEERR', String(e).slice(0,200)); });
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8953/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(700);
  const adv = async (i) => {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 9000 });
    await sleep(200);
    await p.evaluate(k => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, i === undefined ? -1 : i);
    await sleep(110);
  };
  for (let i = 0; i < 6; i++) { console.log('v13 step', i, await p.evaluate(() => S.node)); await adv(); }
  try { await adv(0); } catch(e) {
    console.log('HANG STATE:', JSON.stringify(await p.evaluate(() => ({
      node: S.node, btn: document.querySelectorAll('#acts .btn').length,
      oc: [...document.querySelectorAll('#acts .btn')].map(x=>typeof x.onclick),
      stageHTML: document.getElementById('stage').innerHTML.slice(0,60),
      ghost: document.querySelectorAll('.stghost').length
    }))));
    throw e;
  }
  await adv(); await adv();                      // -> s04x
  await p.waitForFunction(() => !!window.__mg, { timeout: 8000 });
  await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
  await adv();                                   // -> s05

  const readMap = () => p.evaluate(() => document.getElementById('hMap').textContent);
  assert((await readMap()).includes('1/3'), '首轮后应为 1/3: ' + await readMap());

  // 回溯两次重选同一决定（模拟 4/3 触发路径）
  for (let r = 0; r < 2; r++) {
    await p.evaluate(() => document.getElementById('hudMap').click());
    await sleep(600);
    await p.evaluate(() => {
      const el = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'b');
      el.click();
    });
    await sleep(500);
    const hasConfirm = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display !== 'none');
    assert(hasConfirm, '回溯确认卡未出现');
    await p.click('#jYes');
    await sleep(500);
    await adv(); // 选 B
    await adv(); await adv();
    await p.waitForFunction(() => !!window.__mg, { timeout: 8000 });
    await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
    const txt = await readMap();
    assert(/决策 [0-3]\/3/.test(txt), '回溯' + (r + 1) + '次后计数越界: ' + txt);
  }
  const fin = await readMap();
  console.log('final hMap:', fin);
  await b.close(); srv.close();
  if (fails.length) { console.log('FAIL', fails); process.exit(1); }
  console.log('HUD_COUNT_PASS');
})();
