// v0.9 Astra 补验：log 全状态归档/回溯前后缀、树三态与不可跳、清除双确认+刷新归零、竖屏按钮可见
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
}).listen(8940);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8940/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(200);
  return { p, ctx };
}
async function advance(p, i) {
  await p.waitForFunction(() => {
    const bs = document.querySelectorAll('#acts .btn');
    return bs.length > 0 && [...bs].some(x => x.onclick);
  }, { timeout: 9000 });
  await sleep(100);
  await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === undefined || k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, i);
  await sleep(90);
}
async function waitGame(p) { await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); }
function inView(sel) {
  return [...document.querySelectorAll(sel)].every(b => { const r = b.getBoundingClientRect(); return r.top < window.innerHeight && r.bottom > 0 && r.width > 10; });
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* 1. log：单据/对白/旁白归档 + 上菜中可开 + 结算摘要 + 死局摘要 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p);
    // 上菜中打开记录
    await p.evaluate(() => document.getElementById('logBtn').click());
    await sleep(500);
    const duringGame = await p.evaluate(() => getComputedStyle(document.getElementById('logov')).display === 'block');
    assert(duringGame, '上菜中无法打开记录');
    await p.evaluate(() => document.getElementById('logClose').click());
    await sleep(500);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p); // s05-s08
    const kinds = await p.evaluate(() => {
      const s = (window.otDebug().log || []).map(e => e.lines.map(l => l.sp ? 'd' : (l.note ? 'n' : 't')).join('')).join('');
      return { hasDialog: s.includes('d'), hasNar: s.includes('t'), hasNote: s.includes('n') };
    });
    assert(kinds.hasDialog && kinds.hasNar, `log 缺对白/旁白: ${JSON.stringify(kinds)}`);
    // 打通到结算，验证摘要行
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 5; i++) await advance(p);
    await advance(p, 1); // s18c 不接加单
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 40; i++) {
      const node = await p.evaluate(() => window.otDebug().node);
      if (node === 'settle') break;
      const isQ = (node === 'q1' || node === 'q2' || node === 'q3');
      await p.evaluate(k => { const b = [...document.querySelectorAll('#acts .btn')]; if (b.length) (b[k] || b[b.length - 1]).click(); }, isQ ? 0 : 999);
      await sleep(140);
    }
    await sleep(600);
    const settleLog = await p.evaluate(() => {
      const lg = window.otDebug().log || [];
      return lg[lg.length - 1].lines[0].t;
    });
    assert(settleLog.includes('【结算】') && settleLog.includes('期末现金'), `结算摘要缺失: "${settleLog}"`);
    // 结算页可开记录
    await p.evaluate(() => document.getElementById('logBtn').click());
    await sleep(400);
    const atSettle = await p.evaluate(() => getComputedStyle(document.getElementById('logov')).display === 'block');
    assert(atSettle, '结算页无法打开记录');
    await p.evaluate(() => document.getElementById('logClose').click());
    await sleep(500);
    await ctx.close();
  }

  /* 2. 死局摘要 + log 回溯：共同前缀保留/旧路线消失/新路线写入 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    // 回溯决定二前：走到 s10 记录旧路线
    await advance(p, 0); await advance(p); // C2A + fb
    await advance(p); // s10
    const beforeNodes = await p.evaluate(() => (window.otDebug().log || []).map(e => e.node));
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(500);
    await p.evaluate(() => {
      const el = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's09' && c.dataset.k === 'b');
      el.click();
    });
    await sleep(250);
    await p.click('#jYes');
    await sleep(400);
    const afterNodes = await p.evaluate(() => (window.otDebug().log || []).map(e => e.node));
    assert(afterNodes[0] === 's00p1' && beforeNodes[0] === 's00p1', '共同前缀 s00p1 丢失');
    assert(!afterNodes.includes('s10'), '回溯后旧路线 s10 仍在 log');
    assert(afterNodes.every(n => beforeNodes.includes(n)), '回溯后出现了前缀之外的多余记录');
    await advance(p, 1); await advance(p); // 新路线 C2B + fb
    const newNodes = await p.evaluate(() => (window.otDebug().log || []).map(e => e.node));
    assert(newNodes.includes('s09b') && newNodes.includes('s10'), `新路线未写入: ${newNodes.join(',')}`);
    await ctx.close();
  }

  /* 3. 树三态 + 跨局可见不可跳 + 计数 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); // C1 A（本局选中=绿）
    // 直接开局中开树：a=on 本局，b=灰
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(600);
    const mid = await p.evaluate(() => {
      const a = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'a');
      const bb = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'b');
      return { aCls: a.className, aTxt: a.textContent, bCls: bb.className };
    });
    assert(mid.aCls.includes('on') && mid.aTxt.includes('本局'), `本局选中态异常: ${JSON.stringify(mid)}`);
    assert(!mid.bCls.includes('tried') && !mid.bCls.includes('on'), `从未试过应为灰: ${mid.bCls}`);
    await p.evaluate(() => document.getElementById('mapClose').click());
    await sleep(500);
    // 重开新局 → 金色 tried + 不可跳
    await p.goto('http://127.0.0.1:8940/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvStart'); await sleep(300);
    await p.click('#owNew'); await sleep(400);
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(600);
    const fresh = await p.evaluate(() => {
      const a = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'a');
      return a ? { cls: a.className, txt: a.textContent } : null;
    });
    assert(fresh && fresh.cls.includes('tried') && (fresh.txt.includes('✓') || fresh.txt.includes('试过')), `跨局 tried 态异常: ${JSON.stringify(fresh)}`);
    // 本局未到 → 点它弹 toast 不可跳
    await p.evaluate(() => {
      const a = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'a');
      a.click();
    });
    await sleep(400);
    const nodeStill = await p.evaluate(() => window.otDebug().node);
    assert(nodeStill === 's00p1', `本局未到却被跳转: ${nodeStill}`);
    await p.evaluate(() => document.getElementById('mapClose').click());
    await sleep(400);
    await ctx.close();
  }

  /* 4. 死局摘要 + 结局计数 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 2); // 死局 d1a
    await sleep(300);
    await p.click('#dcYes');
await advance(p); await advance(p); await advance(p); // d1a->d1b->d1c->dead1
    await sleep(500);
    const deadLog = await p.evaluate(() => {
      const lg = window.otDebug().log || [];
      return lg.length ? lg[lg.length - 1].lines[0].t : '';
    });
    assert(deadLog.includes('【结局】'), `死局摘要缺失: "${deadLog}"`);
    const counts = await p.evaluate(() => {
      const t = JSON.parse(localStorage.getItem('ot_tree'));
      return { ends: t.endings || {} };
    });
    assert(counts.ends.deal, `结局未标记: ${JSON.stringify(counts)}`);
    await ctx.close();
  }

  /* 5. 清除双确认 + 刷新全归零 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0);
    await p.goto('http://127.0.0.1:8940/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvClear');
    await sleep(300);
    const step1 = await p.evaluate(() => document.getElementById('confirm').textContent.includes('清除所有进度'));
    assert(step1, '清除第一步确认未弹出');
    await p.click('#clYes');
    await sleep(300);
    const step2 = await p.evaluate(() => document.getElementById('confirm').textContent.includes('不可恢复'));
    assert(step2, '清除第二步确认未弹出');
    await p.click('#cl2Yes');
    await sleep(400);
    await p.goto('http://127.0.0.1:8940/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    const wiped = await p.evaluate(() => ['ot_save','ot_routes','ot_ach','ot_tree'].every(k => localStorage.getItem(k) === null));
    assert(wiped, '刷新后仍有残留进度');
    const noResume = !(await p.$('#cvResume'));
    assert(noResume, '清除后仍有继续按钮');
    await ctx.close();
  }

  /* 6. 竖屏按钮可见性（树/记录/确认卡） */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0);
    const vis1 = await p.evaluate(inView, '#logBtn');
    assert(vis1, '记录按钮不在视口');
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(700);
    const vis2 = await p.evaluate(inView, '#mapClose');
    assert(vis2, '树面板关闭按钮不在视口');
    await p.evaluate(() => document.getElementById('mapClose').click());
    await sleep(500);
    await p.evaluate(() => { document.getElementById('logBtn').click(); });
    await sleep(500);
    const vis3 = await p.evaluate(inView, '#logClose');
    assert(vis3, '记录面板关闭按钮不在视口');
    await p.evaluate(() => document.getElementById('logClose').click());
    await sleep(500);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V09B_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
