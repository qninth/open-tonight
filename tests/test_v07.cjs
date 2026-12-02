// v0.7 Astra 实测补充：失败重试/取消保留/死局从头再来/回溯后跑完整新路线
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
}).listen(8937);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8937/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(200);
  await p.click('#cvStart');
  await sleep(300);
  return { p, ctx };
}
async function advance(p, choiceIdx) {
  await p.waitForFunction(() => {
    const bs = document.querySelectorAll('#acts .btn');
    return bs.length > 0 && [...bs].some(x => x.onclick);
  }, { timeout: 9000 });
  await sleep(100);
  const bs = await p.$$('#acts .btn');
  const t = (choiceIdx === undefined) ? bs[bs.length - 1] : bs[choiceIdx];
  await t.click();
  await sleep(90);
}
async function waitGame(p) { await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); }

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* 1. 常规失败 → 回到上一个决定（=最近经过的决定 s03） */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p); // C1A fb s04x
    await waitGame(p);
    await p.evaluate(() => window.otFinishGame(false));
    await sleep(900);
    /* v0.10: 失败落入正式结局弧 f1a→f1d */
    const st0 = await p.evaluate(() => window.otDebug());
    assert(st0.node === 'f1a', `失败后节点 ${st0.node} ≠ f1a`);
    await p.evaluate(() => window.otGo('f1d'));
    await sleep(500);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 'f1d', `失败结局卡 ${st.node} ≠ f1d`);
    /* v0.10: 失败卡双出口 —— 回到上一个决定（=最近决定 s03），随后重选可正常打到 s05 */
    const btns2 = await p.$$('#acts .btn');
    let back2 = null;
    for (const bb of btns2) { const t = await bb.evaluate(el => el.textContent); if (t.includes('回到上一个决定')) { back2 = bb; break; } }
    await back2.click();
    await sleep(500);
    const st2 = await p.evaluate(() => window.otDebug());
    assert(st2.node === 's03', `失败卡回退 ${st2.node} ≠ s03`);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true));
    await sleep(400);
    const st3 = await p.evaluate(() => window.otDebug());
    assert(st3.node === 's05', `重选后 ${st3.node} ≠ s05`);
    await ctx.close();
  }

  /* 2. 剧情线：取消保留进度 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    await advance(p); // s05
    const before = await p.evaluate(() => JSON.stringify(window.otDebug()));
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(300);
    await p.evaluate(() => {
      const opts = [...document.querySelectorAll('#map .ott-chip')];
      opts.find(o => o.dataset.node === 's03' && o.dataset.k === 'a').click();
    });
    await sleep(250);
    await p.click('#jNo');
    await sleep(300);
    const after = await p.evaluate(() => JSON.stringify(window.otDebug()));
    assert(after === before, '取消后进度未完整保留（状态被改动）');
    await ctx.close();
  }

  /* 3. 死局 → 从头再来 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 2); // 死局 d1a
    await sleep(300);
    await p.click('#dcYes');
await advance(p); await advance(p); await advance(p); // -> dead1
    await sleep(500);
    const btns = await p.$$('#acts .btn');
    let restartBtn = null;
    for (const bb of btns) { const t = await bb.evaluate(el => el.textContent); if (t.includes('从头再来')) { restartBtn = bb; break; } }
    await restartBtn.click();
    await sleep(500);
    const atCover = await p.evaluate(() => {
      const c = document.getElementById('cover');
      return getComputedStyle(c).display !== 'none' && !!document.getElementById('cvStart');
    });
    assert(atCover, '从头再来未回封面');
    const sv = await p.evaluate(() => localStorage.getItem('ot_save'));
    assert(sv && JSON.parse(sv).node === 'cover', `从头再来后存档 ${sv && sv.slice(0, 30)}`);
    const ach = await p.evaluate(() => localStorage.getItem('ot_ach'));
    assert(ach && ach.includes('deal'), '成就应保留');
    await ctx.close();
  }

  /* 4. 回溯后跑完整新路线到结算 */
  {
    const { p, ctx } = await newGame(b);
    // 走 A A 到 s14 前
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p); // C2 A + fb
    for (let i = 0; i < 4; i++) await advance(p); // s10-s13
    // 回溯到决定二，改选 B
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(300);
    await p.evaluate(() => {
      const opts = [...document.querySelectorAll('#map .ott-chip')];
      opts.find(o => o.dataset.node === 's09' && o.dataset.k === 'b').click();
    });
    await sleep(250);
    await p.click('#jYes');
    await sleep(400);
    let st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's09' && st.flags.menuFull === 0, '回溯决定二状态异常');
    // 重选 B 并打通到结算
    await advance(p, 1); await advance(p); // C2 B + fb
    for (let i = 0; i < 4; i++) await advance(p); // s10-s13
    await advance(p, 0); await advance(p); // C3 A + fb
    for (let i = 0; i < 5; i++) await advance(p); // s15-s18 + s18b
    await advance(p, 1); // s18c 不接加单
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 40; i++) {
      const node = await p.evaluate(() => window.otDebug().node);
      if (node === 'settle') break;
      if (node === 'q1' || node === 'q2' || node === 'q3') await advance(p, 0);
      else await advance(p);
    }
    await sleep(600);
    st = await p.evaluate(() => window.otDebug());
    assert(st.flags.menuSign === 1 && st.flags.backpay === 1, '重选路线 flags 异常');
    assert(st.cash === 10500, `回溯重选后终局现金 ${st.cash} ≠ 10500（ABA 路线）`);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V07_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
