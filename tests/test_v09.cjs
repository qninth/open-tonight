// v0.9 实测：g2 分支盘数 / log 记录与回溯截断 / 树收集三态 / 覆盖确认 / 清除进度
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
}).listen(8939);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8939/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(200);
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

  /* 1. g2 分支盘数：结薪 4 盘 / 退款 6 盘 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p); // C1A fb s04x
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p); // C2A fb
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p); // C3A 结薪 fb
    for (let i = 0; i < 5; i++) await advance(p); // s15-s18 + s18b
    await advance(p, 1); // s18c 不接加单
    await waitGame(p);
    const g = await p.evaluate(() => ({ n: window.__mg.def.dishes.length, title: window.__mg.def.title }));
    assert(g.n === 4, `结薪路 g2 盘数 ${g.n} ≠ 4`);
    assert(g.title.includes('替你'), `结薪路 g2 标题 "${g.title}"`);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    await ctx.close();
  }
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 1); await advance(p); // C3B 退款 fb
    for (let i = 0; i < 5; i++) await advance(p);
    await advance(p, 1); // s18c 不接加单
    await waitGame(p);
    const g = await p.evaluate(() => ({ n: window.__mg.def.dishes.length, title: window.__mg.def.title }));
    assert(g.n === 6, `退款路 g2 盘数 ${g.n} ≠ 6`);
    assert(g.title.includes('自己扛'), `退款路 g2 标题 "${g.title}"`);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    await ctx.close();
  }

  /* 2. log 记录 + 覆盖确认 + 清除进度 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p); // s00-s02
    let st = await p.evaluate(() => window.otDebug());
    assert((st.log || []).length >= 3, `log 记录 ${st.log.length} < 3`);
    // 打开记录面板
    await p.evaluate(() => document.getElementById('logBtn').click());
    await sleep(500);
    const logOpen = await p.evaluate(() => getComputedStyle(document.getElementById('logov')).display === 'block' && document.querySelectorAll('.logrow, .lognar').length >= 3);
    assert(logOpen, '记录面板未正常打开/内容缺失');
    await p.evaluate(() => document.getElementById('logClose').click());
    await sleep(500);
    // 存档存在 → 刷新到封面 → 今晚开店弹确认
    await p.goto('http://127.0.0.1:8939/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvStart');
    await sleep(400);
    const ow = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display === 'flex');
    assert(ow, '有进度时新开局未弹覆盖确认');
    await p.click('#owKeep');
    await sleep(400);
    st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's03', `覆盖确认-继续 节点 ${st.node} ≠ s03`);
    // 清除进度
    await p.goto('http://127.0.0.1:8939/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvClear');
    await sleep(300);
    await p.click('#clYes');
    await sleep(300);
    await p.click('#cl2Yes');
    await sleep(400);
    const cleared = await p.evaluate(() => localStorage.getItem('ot_save') === null && localStorage.getItem('ot_routes') === null);
    assert(cleared, '清除进度未清空');
    const noResume = !(await p.$('#cvResume'));
    assert(noResume, '清除后仍有继续按钮');
    await ctx.close();
  }

  /* 3. 树收集三态：选过→重开→tried 标记 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); // C1 A
    const treeMark = await p.evaluate(() => localStorage.getItem('ot_tree'));
    assert(treeMark && treeMark.includes('"a"'), `ot_tree 未标记 a: ${treeMark}`);
    // 重开（覆盖确认 → 重新开店）
    await p.goto('http://127.0.0.1:8939/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvStart'); await sleep(300);
    await p.click('#owNew'); await sleep(400);
    // 开分支树看 tried
    await p.evaluate(() => document.getElementById('hudMap').click());
    await sleep(600);
    const chips = await p.evaluate(() => {
      const el = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'a');
      return el ? el.className : '';
    });
    assert(chips.includes('tried'), `重开后 a 选项应带 tried: "${chips}"`);
    const progress = await p.evaluate(() => document.querySelector('.ott-progress').textContent);
    assert(progress.includes('1/7') || progress.includes('1/8'), `收集进度显示异常: "${progress}"`);
    await ctx.close();
  }

  /* 4. log 回溯截断 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    const before = await p.evaluate(() => window.otDebug().log.length);
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(500);
    await p.evaluate(() => {
      const el = [...document.querySelectorAll('#map .ott-chip')].find(c => c.dataset.node === 's03' && c.dataset.k === 'b');
      el.click();
    });
    await sleep(250);
    await p.click('#jYes');
    await sleep(400);
    const after = await p.evaluate(() => window.otDebug().log.length);
    assert(after < before, `回溯后 log 未截断 (${after} vs ${before})`);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V09_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
