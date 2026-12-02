// v16 回归：上菜屏消息条/金额飘字与菜卡零重叠（用户报过"字幕挡菜名"）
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
}).listen(8962);
const fails = [];
const assert = (c, m) => { if (!c) fails.push(m); };
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8962/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(() => { const bs = document.querySelectorAll('#acts .btn'); return bs.length > 0 && [...bs].some(x => x.onclick); }, { timeout: 9000 });
    await sleep(120);
    await p.evaluate(k => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === -1 || k === undefined ? bs[bs.length - 1] : bs[k]).click(); }, i === undefined ? -1 : i);
    await sleep(150);
  };
  for (let i = 0; i < 3; i++) await adv();
  await adv(0); await adv(); await adv();
  await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); await sleep(800);

  // 触发投诉消息（耐心归零路径），消息显示期间测重叠
  await p.evaluate(() => { const g = window.__mg; if (g) { g.pats['1'] = 1; } });
  await sleep(400);
  const shown = await p.evaluate(() => {
    const m = document.querySelector('.mg-msg');
    return m && m.classList.contains('show');
  });
  assert(shown, '投诉消息未触发显示');
  const r = await p.evaluate(() => {
    const msg = document.querySelector('.mg-msg').getBoundingClientRect();
    const dishes = [...document.querySelectorAll('.dish')].filter(d => d.style.display !== 'none').map(d => {
      const b = d.getBoundingClientRect();
      return { name: d.textContent.trim().slice(0, 8), l: b.left, t: b.top, rr: b.right, bt: b.bottom };
    });
    const hits = dishes.filter(d => !(msg.right <= d.l + 1 || msg.left >= d.rr - 1 || msg.bottom <= d.t + 1 || msg.top >= d.bt - 1)).map(d => d.name);
    const grid = document.querySelector('.mg-grid').getBoundingClientRect();
    const gridHit = !(msg.right <= grid.left || msg.left >= grid.right || msg.bottom <= grid.top || msg.top >= grid.bottom);
    const tray = document.querySelector('.mg-tray').getBoundingClientRect();
    const trayHit = !(msg.right <= tray.left || msg.left >= tray.right || msg.bottom <= tray.top || msg.top >= tray.bottom);
    return { hits, gridHit, trayHit, msgY: Math.round(msg.top) };
  });
  assert(r.hits.length === 0, '消息条仍遮挡菜卡: ' + JSON.stringify(r.hits));
  assert(!r.gridHit, '消息条压住桌格区');
  assert(!r.trayHit, '消息条压住托盘区 y=' + r.msgY);

  // 金额飘字在 mg 模式下移到底部（不压网格）
  await p.evaluate(() => { window.__sfx = 1; });
  await p.evaluate(() => { const t = document.getElementById('delta'); t.className = 'show pop pos'; });
  await sleep(120);
  const dy = await p.evaluate(() => document.getElementById('delta').getBoundingClientRect().top);
  assert(dy > 700, '上菜模式飘字未下移: top=' + Math.round(dy));

  await b.close(); srv.close();
  if (fails.length) { console.log('FAIL', fails); process.exit(1); }
  console.log('MG_MSG_SAFE_PASS');
})();
