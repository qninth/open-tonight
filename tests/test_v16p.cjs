// v16 承诺系统：选项记录→上菜角标→验收→结算回扣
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
}).listen(8963);
const fails = [];
const assert = (c, m) => { if (!c) fails.push(m); };
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8963/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(() => { const bs = document.querySelectorAll('#acts .btn'); return bs.length > 0 && [...bs].some(x => x.onclick); }, { timeout: 9000 });
    await sleep(120);
    await p.evaluate(k => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === -1 || k === undefined ? bs[bs.length - 1] : bs[k]).click(); }, i === undefined ? -1 : i);
    await sleep(160);
  };
  for (let i = 0; i < 3; i++) await adv();
  // 选项屏带承诺徽标
  const pmz = await p.evaluate(() => [...document.querySelectorAll('#acts .btn .sub .pmz')].map(e => e.textContent));
  assert(pmz.length >= 2, '承诺徽标未渲染: ' + JSON.stringify(pmz));
  await adv(1); // s03 B 签字 → 诺：凉菜先上 6 号桌（first）
  await adv(); await adv();
  await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); await sleep(900);
  // 6 号桌挂角标
  const marked = await p.evaluate(() => !!document.querySelector('.mt.promise[data-t="6"]'));
  assert(marked, '6 号桌承诺角标未出现');
  // 记录
  const rec = await p.evaluate(() => (window.otDebug().promises || []).map(x => x.label));
  assert(rec.some(x => x.includes('6 号桌')), '承诺未记录: ' + JSON.stringify(rec));
  // 先上 6 号（first 兑现）
  const dragAny = async (sel, table) => {
    const dish = await p.$(sel); const tgt = await p.$('.mt[data-t="' + table + '"]');
    if (!dish || !tgt) return false;
    const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
    await p.mouse.move(db.x + db.width / 2, db.y + db.height / 2);
    await p.mouse.down();
    await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2, { steps: 8 });
    await p.mouse.up();
    await sleep(280);
    return true;
  };
  await dragAny('.dish[data-t="6"]', 6);
  await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
  const done1 = await p.evaluate(() => (window.otDebug().promises || []).filter(x => x.game === 'g1').map(x => x.done));
  assert(done1[0] === true, 'g1 first 承诺未判定兑现: ' + JSON.stringify(done1));

  // 跑到结算看回扣行
  await adv();
  await p.evaluate(() => window.otGoto('s31')); await sleep(300);
  for (let i = 0; i < 12; i++) {
    const node = await p.evaluate(() => window.otDebug().node);
    if (node === 'settle') break;
    await p.waitForFunction(() => { const bs = document.querySelectorAll('#acts .btn'); return bs.length > 0 && [...bs].some(x => x.onclick); }, { timeout: 8000 }).catch(() => {});
    await sleep(120);
    await p.evaluate(() => { const bs = [...document.querySelectorAll('#acts .btn')]; if (bs.length) bs[bs.length - 1].click(); });
    await sleep(300);
  }
  await sleep(1200);
  const prow = await p.evaluate(() => {
    const rows = [...document.querySelectorAll('.prow')].map(e => e.textContent);
    return rows;
  });
  assert(prow.some(r => r.includes('守住了')), '结算缺承诺回扣行: ' + JSON.stringify(prow));
  console.log('promises rows:', JSON.stringify(prow));
  await b.close(); srv.close();
  if (fails.length) { console.log('FAIL', fails); process.exit(1); }
  console.log('V16_PROMISE_PASS');
})();
