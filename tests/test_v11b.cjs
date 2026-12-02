// v0.11 补证：首屏四要素20秒内 / 树三态 / 催菜链 / 入口不重叠 / 结局计数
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
}).listen(8945);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }
async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8945/?fast=1', { waitUntil: 'load' });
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
async function waitGame(p) { await p.waitForFunction(() => !!window.__mg, { timeout: 9000 }); }

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* 1. 首屏四要素（收条/师傅签名/缺钱/债主）在 s01+s02 两屏内立住 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 4; i++) await advance(p); // s00p1..s00 -> s01
    await sleep(300);
    const t1 = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(t1.includes('散伙饭') || t1.includes('收条'), `s01 四要素不全: "${t1.slice(0,60)}"`);
    await advance(p); await sleep(300); // s01 -> s02
    const t2 = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(t2.includes('债主'), `s02 缺债主压力`);
    assert(t2.includes('按章办') || t2.includes('围裙'), `s02 债主戏份不足: "${t2.slice(0,60)}"`);
    await ctx.close();
  }

  /* 2. 树三态：on/unvisited/tried 三类同屏断言 + 结局点亮计数 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); // C1A -> 本局 on
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(700);
    const st1 = await p.evaluate(() => {
      const chips = [...document.querySelectorAll('#map .ott-chip')];
      return {
        on: chips.filter(c => c.className.includes(' on')).length,
        untouched: chips.filter(c => c.className.includes('unvisited')).length,
        triedTxt: chips.filter(c => c.textContent.includes('试过')).length
      };
    });
    assert(st1.on === 1, `本局 on 态 ${st1.on} ≠ 1`);
    assert(st1.untouched >= 5, `未走过态 ${st1.untouched} < 5`);
    await p.evaluate(() => document.getElementById('mapClose').click());
    await sleep(500);
    // 重开→此前选过的 a 变 tried
    await p.goto('http://127.0.0.1:8945/?fast=1', { waitUntil: 'load' });
    await sleep(400);
    await p.click('#cvStart'); await sleep(300);
    await p.click('#owNew'); await sleep(400);
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(700);
    const st2 = await p.evaluate(() => {
      const chips = [...document.querySelectorAll('#map .ott-chip')];
      const a = chips.find(c => c.dataset.node === 's03' && c.dataset.k === 'a');
      return { tried: a ? a.className.includes('tried') : false, txt: a ? a.textContent : '' };
    });
    assert(st2.tried && (st2.txt.includes('✓') || st2.txt.includes('试过')), `跨局 tried 态异常: ${JSON.stringify(st2)}`);
    await p.evaluate(() => document.getElementById('mapClose').click());
    await sleep(400);
    // 结局点亮计数：死局后 achievements 含 deal，图鉴题头 结局 1/3
    await p.evaluate(() => { window.otGo('s09'); });
    await sleep(400);
    await p.evaluate(() => {
      const c = NODES.s09.choice.c;
      c.apply();
      markPicked('c'); markTree('s09', 'c');
      save();
      go('d1a');
    });
    await sleep(300);
    await advance(p); await advance(p); await advance(p);
    await sleep(400);
    const endInfo = await p.evaluate(() => ({
      node: S.node,
      ach: localStorage.getItem('ot_ach') || '',
      sub: (function(){ document.getElementById('hudMap').click(); return ''; })()
    }));
    await sleep(600);
    const sub = await p.evaluate(() => document.querySelector('.ott-progress').textContent);
    assert(endInfo.ach.includes('deal'), `死局成就未落盘: ${endInfo.ach}`);
    assert(sub.includes('1/3'), `图鉴结局计数 "${sub}" ≠ 1/3`);
    const lit = await p.evaluate(() => document.querySelectorAll('#map .ott-node.end.lit').length);
    assert(lit === 1, `点亮结局 ${lit} ≠ 1`);
    await ctx.close();
  }

  /* 3. 催菜链：耐心 <35% 出现催菜标，归零后红框投诉 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p);
    await p.evaluate(() => { window.__mg.pats[1] = 30; }); // 1 号桌 30/110 ticks ≈ 27%
    await sleep(600);
    const urge = await p.evaluate(() => ({
      urge: document.querySelectorAll('.mt.urge').length,
      txt: document.querySelector('.mt[data-t="1"] .mt-d') ? document.querySelector('.mt[data-t="1"] .mt-d').textContent : ''
    }));
    assert(urge.urge >= 1, `催菜标未出现 ${urge.urge}`);
    await p.evaluate(() => { window.__mg.pats[1] = 2; });
    await sleep(700);
    const comp = await p.evaluate(() => ({
      compl: document.querySelectorAll('.mt[data-t="1"].compl').length,
      n: (window.otDebug().complaints || []).length
    }));
    assert(comp.compl === 1 && comp.n === 1, `投诉链异常 ${JSON.stringify(comp)}`);
    await ctx.close();
  }

  /* 4. 入口布局：记录按钮与 HUD 剧情线不相交 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(400);
    const m = await p.evaluate(() => {
      const a = document.getElementById('logBtn').getBoundingClientRect();
      const b = document.getElementById('hudMap').getBoundingClientRect();
      const overlap = !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom);
      return { overlap, a: [a.left, a.top, a.right, a.bottom], b: [b.left, b.top, b.right, b.bottom] };
    });
    assert(!m.overlap, `记录与剧情线入口相交: ${JSON.stringify(m)}`);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V11B_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
