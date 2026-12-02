// v0.7 审计：屏字数 + 全角色台词导出 + 首屏逐字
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
}).listen(8936);

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8936/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart');
  await p.click('#cvStart');
  await sleep(300);

  const data = await p.evaluate(() => {
    const combos = [
      {}, {menuFull:1}, {menuSign:1}, {backpay:1}, {refund:1},
      {menuFull:1,backpay:1}, {menuSign:1,refund:1}, {menuFull:1,refund:1}, {menuSign:1,backpay:1},
      {coolerPaid:1,menuFull:1,backpay:1}, {debtPromise:1,menuSign:1,refund:1}
    ];
    const screens = [];
    const speakers = {};
    for (const id of Object.keys(NODES)) {
      const nd = NODES[id];
      if (!nd.lines && !nd.linesFn) continue;
      let worst = 0, worstLines = [];
      for (const f of combos) {
        const save = Object.assign({}, S.flags);
        Object.assign(S.flags, f);
        let lines = [];
        try { lines = nd.linesFn ? nd.linesFn() : (nd.lines || []); } catch (e) { lines = nd.lines || []; }
        Object.assign(S.flags, save);
        if (!lines.length) continue;
        const chars = lines.map(l => (l.t || '') + (l.note || '') + (l.sp || '')).join('').length;
        if (chars > worst) { worst = chars; worstLines = lines; }
      }
      screens.push({ id, chars: worst });
      for (const l of worstLines) {
        if (l.sp) { (speakers[l.sp] = speakers[l.sp] || []).push((l.t || '')); }
      }
    }
    return { screens, speakers };
  });

  // 首屏逐字核对
  await p.evaluate(() => window.otGo('s01'));
  await sleep(400);
  const firstScreen = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
  const expect = ['开席前，老太太把一张三十年前的收条拍在柜台上。', '"十二桌，我付过了。你师傅收的钱。"', '落款三个字：许立春，你师傅。这钱随他埋进了土里。', '后厨等钱买菜。你点开余额——3,000 元。'];
  let firstOk = true;
  for (const e of expect) { if (!firstScreen.includes(e)) { firstOk = false; } }

  // 选项数值副标核对
  await p.evaluate(() => window.otGo('s03'));
  await sleep(400);
  const c1subs = await p.evaluate(() => [...document.querySelectorAll('#acts .btn .sub')].map(x => x.textContent));
  await p.evaluate(() => window.otGo('s09'));
  await sleep(400);
  const c2subs = await p.evaluate(() => [...document.querySelectorAll('#acts .btn .sub')].map(x => x.textContent));

  // 三按钮样式一致性
  const styles = await p.evaluate(() => {
    const bs = [...document.querySelectorAll('#acts .btn')];
    return bs.map(b => { const s = getComputedStyle(b); return s.fontSize + '|' + s.fontWeight + '|' + s.color; });
  });

  await b.close(); srv.close();

  const over = data.screens.filter(s => s.chars > 90).sort((a, b) => b.chars - a.chars);
  console.log('== 首屏逐字:', firstOk ? 'PASS' : 'FAIL');
  console.log('== C1 数值副标:', JSON.stringify(c1subs));
  console.log('== C2 数值副标:', JSON.stringify(c2subs));
  console.log('== 三按钮样式一致:', styles.length === 3 && styles.every(s => s === styles[0]) ? 'PASS' : JSON.stringify(styles));
  console.log('== 超90字屏（' + over.length + ' 个）:');
  over.forEach(s => console.log(`  ${s.id}: ${s.chars} 字`));
  console.log('== 各角色台词量:');
  Object.keys(data.speakers).forEach(sp => console.log(`  ${sp}: ${data.speakers[sp].length} 句`));
  fs.writeFileSync(path.join(ROOT, 'tests', 'audit_dialog.json'), JSON.stringify(data.speakers, null, 1), 'utf-8');
  console.log('audit_dialog.json written');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
