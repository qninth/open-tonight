// v0.11 实测：收条钩子 / 加菜单到账360 / 加单g2盘数 / 转席确认卡 / 图鉴树全分支常显+结局计数 / 催菜预警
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
}).listen(8944);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }
async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8944/?fast=1', { waitUntil: 'load' });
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
async function toG1(p) {
  await p.click('#cvStart'); await sleep(250);
  for (let i = 0; i < 6; i++) await advance(p);
  await advance(p, 0); await advance(p); await advance(p);
  await waitGame(p);
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* 1. 收条钩子：s01 文案 + 师傅签名 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 4; i++) await advance(p); // s00p1..s00 -> s01
    await sleep(300);
    const txt = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(txt.includes('散伙饭'), 's01 缺收条钩子');
    assert(txt.includes('收条拍在柜上'), 's01 缺师傅签名点');
    await ctx.close();
  }

  /* 2. 加菜单：接单后 g2 多 3 盘，每盘 +120 到账（总 +360），账本入账 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 5; i++) await advance(p); // s15-s18b -> s18c
    await advance(p, 0); // 接单
    await waitGame(p);
    const m = await p.evaluate(() => ({
      dishes: window.__mg.def.dishes.length,
      extras: document.querySelectorAll('.dish.extra').length,
      title: document.querySelector('.mg-title').textContent
    }));
    assert(m.dishes === 7, `加单 g2 盘数 ${m.dishes} ≠ 7（结薪路4+3）`);
    assert(m.extras === 3, `加菜盘 ${m.extras} ≠ 3`);
    assert(m.title.includes('加单'), `加单标题 "${m.title}"`);
    // 先把批次 1（4 盘正席菜）上完
    const dragAny = async (sel, table) => {
      const dish = await p.$(sel);
      if (!dish) return false;
      const tgt = await p.$('.mt[data-t="' + table + '"]');
      const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
      await p.mouse.move(db.x + db.width / 2, db.y + db.height / 2);
      await p.mouse.down();
      await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2, { steps: 8 });
      await p.mouse.up();
      await sleep(300);
      return true;
    };
    for (const t of ['1', '6', '10', '12']) await dragAny('.dish[data-t="' + t + '"]', t);
    // 批次 2 = 3 盘加菜（抢锅设计：正席上齐才出锅）
    for (const t of ['3', '5', '11']) await dragAny('.dish.extra[data-t="' + t + '"]', t);
    const cash = await p.evaluate(() => window.otDebug().cash);
    assert(cash === 900 + 360, `加菜到账后现金 ${cash} ≠ 1260（900+360）`);
    const led = await p.evaluate(() => window.otDebug().ledger.filter(l => (l.t || '').includes('加菜签收')).length);
    assert(led === 3, `加菜账本行 ${led} ≠ 3`);
    await ctx.close();
  }

  /* 3. 转席确认卡：取消不扣押金，确认才走 d1a */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 2);
    await sleep(400);
    const card = await p.evaluate(() => ({
      shown: getComputedStyle(document.getElementById('confirm')).display === 'flex',
      txt: document.getElementById('confirm').textContent
    }));
    assert(card.shown && card.txt.includes('整宴转手'), '转席确认卡未弹出');
    await p.click('#dcNo');
    await sleep(300);
    let st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's09' && !st.flags.soldOut, '取消后状态被污染');
    await advance(p, 2);
    await sleep(300);
    await p.click('#dcYes');
    await sleep(400);
    st = await p.evaluate(() => window.otDebug());
    assert(st.node === 'd1a' && st.flags.soldOut === 1, `确认后 ${st.node}/${st.flags.soldOut}`);
    await ctx.close();
  }

  /* 4. 图鉴树：三分支全常显 + 结局三枚 + 计数 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(700);
    const m = await p.evaluate(() => ({
      chips: document.querySelectorAll('#map .ott-chip').length,
      sub: document.querySelector('.ott-progress').textContent,
      dis: document.querySelectorAll('#map .ott-node').length
    }));
    assert(m.chips === 7, `全分支常显 chips ${m.chips} ≠ 7`);
    assert(m.sub.includes('0/8') && m.sub.includes('0/3'), `图鉴计数 "${m.sub}"`);
    assert(m.dis === 8, `树节点 .ott-node ${m.dis} ≠ 8（根+3决定+上菜崩了+3结局）`);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V11_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
