// v0.12 布局证明：多状态×两视口 下 记录/图鉴入口 与 HUD/正文/选项/面板 零相交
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
}).listen(8948);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

const rects = () => {
  const rb = (el) => { const r = el.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
  const out = {
    log: rb(document.getElementById('logBtn')),
    map: rb(document.getElementById('hudMap')),
    hud: rb(document.getElementById('hud')),
    stage: rb(document.getElementById('stage')),
    acts: [...document.querySelectorAll('#acts .btn')].map(rb),
    toolbar: rb(document.getElementById('toolbar'))
  };
  return out;
};
const inter = (a, b) => !(a.r <= b.l || a.l >= b.r || a.b <= b.t || a.t >= b.b);

async function checkState(p, label) {
  const m = await p.evaluate(rects);
  for (const [k1, v1] of [['log', m.log], ['map', m.map]]) {
    assert(!inter(v1, m.hud), `${label}: ${k1} 与 HUD 相交`);
    assert(!inter(v1, m.stage), `${label}: ${k1} 与正文区相交`);
    m.acts.forEach((a, i) => assert(!inter(v1, a), `${label}: ${k1} 与选项按钮${i} 相交`));
    // 入口自身在视口内
    assert(v1.t >= 0 && v1.b <= 844, `${label}: ${k1} 越出视口`);
  }
  assert(!inter(m.log, m.map), `${label}: 记录与图鉴相互重叠`);
  assert(m.toolbar.b <= m.stage.t + 1, `${label}: 工具条与正文区错位`);
}

async function run(b, width, height) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width, height });
  await p.goto('http://127.0.0.1:8948/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(350);
  const adv = async (i) => {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 9000 });
    await sleep(100);
    await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === undefined || k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, i);
    await sleep(120);
  };
  // 状态1：长文本屏 s01/s02
  await checkState(p, `${width}px 开场长文`);
  for (let i = 0; i < 6; i++) await adv(); // s00p1..s02 -> s03
  // 状态2：选择屏 s03（选项出现）
  await p.waitForFunction(() => document.querySelectorAll('#acts .btn').length === 2, { timeout: 8000 });
  await sleep(200);
  await checkState(p, `${width}px 选择屏`);
  await adv(0); await adv(); await adv();
  // 状态3：小游戏
  await p.waitForFunction(() => !!window.__mg, { timeout: 9000 });
  await sleep(300);
  await checkState(p, `${width}px 小游戏`);
  await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
  for (let i = 0; i < 4; i++) await adv();
  await adv(0); await adv();
  for (let i = 0; i < 4; i++) await adv();
  await adv(0); await adv();
  for (let i = 0; i < 5; i++) await adv();
  await adv(1);
  await p.waitForFunction(() => !!window.__mg, { timeout: 9000 });
  await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
  // 状态4：结算页（长账本）
  for (let i = 0; i < 40; i++) {
    const node = await p.evaluate(() => window.otDebug().node);
    if (node === 'settle') break;
    const isQ = (node === 'q1' || node === 'q2' || node === 'q3');
    await p.evaluate(k => { const b = [...document.querySelectorAll('#acts .btn')]; if (b.length) (b[k] || b[b.length - 1]).click(); }, isQ ? 0 : 999);
    await sleep(140);
  }
  await sleep(600);
  await checkState(p, `${width}px 结算页`);
  // 状态5：图鉴面板打开时，工具条仍在其上方之外（面板为覆盖层，可接受），关闭后回原场景
  await p.evaluate(() => document.getElementById('hudMap').click());
  await sleep(600);
  await checkState(p, `${width}px 图鉴开着`);
  await p.evaluate(() => document.getElementById('mapClose').click());
  await sleep(500);
  const back = await p.evaluate(() => getComputedStyle(document.getElementById('map')).display === 'none');
  assert(back, `${width}px 图鉴关闭未回原场景`);
  await ctx.close();
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  await run(b, 390, 844);
  await run(b, 320, 640);
  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V12_LAYOUT_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
