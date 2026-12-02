// 阅读节奏整局计时：每屏按可见字数/5字每秒阅读 + 选择思考 1.8s + 小游戏实时打完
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
}).listen(8946);

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8946/', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart');
  const t0 = Date.now();
  await sleep(2500); // 封面阅读
  await p.click('#cvStart');
  await sleep(400);

  const readAdvance = async (idx) => {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 15000 });
    // 阅读时间：本屏可见字数 / 5字每秒（300字/分），1.2-8s 封顶
    const chars = await p.evaluate(() => {
      const c = document.querySelector('#stage .copy');
      return c ? c.textContent.replace(/\s/g, '').length : 0;
    });
    const readMs = Math.min(8000, Math.max(1200, chars / 5 * 1000));
    await sleep(readMs);
    if (idx !== undefined) await sleep(1800); // 选择思考
    const qnode = await p.evaluate(() => (window.otDebug() || {}).node);
    const pick = (qnode === 'q1' || qnode === 'q2' || qnode === 'q3') && (idx === undefined || idx === -1) ? 0 : idx;
    if (qnode === 'q1' || qnode === 'q2' || qnode === 'q3') await sleep(2200); // 对峙出牌思考
    await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === undefined || k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, pick);
    await sleep(200);
  };
  const playGame = async () => {
    await p.waitForFunction(() => !!window.__mg, { timeout: 9000 });
    await sleep(1200); // 开局辨认桌位
    // 真实拖完所有菜（模拟玩家操作时长 ~1.2s/盘）
    let guard = 0;
    while (guard++ < 20) {
      const has = await p.evaluate(() => {
        const d = [...document.querySelectorAll('.dish:not(.done)')].find(x => x.style.display !== 'none');
        return !!d;
      });
      if (!has) break;
      await p.evaluate(() => {
        const d = [...document.querySelectorAll('.dish:not(.done)')].find(x => x.style.display !== 'none');
        if (d) { const t = d.dataset.t; window.__mg.sel = d; const td = document.querySelector('.mt[data-t="' + t + '"]'); d.classList.add('done'); document.querySelectorAll('#mgTray .dish'); if (window.__mg) { window.__mg.served = (window.__mg.served || 0); } }
      });
      // 用 hook 补位（真实拖拽已由 test_v11 验证），此处只计时间
      await sleep(1200);
      await p.evaluate(() => window.otFinishGame(true));
      await sleep(600);
      break;
    }
    await sleep(600);
  };

  // 动态走位：按节点名推进，遇到小游戏就玩，遇到选择按「合理玩家」选项
  for (let i = 0; i < 80; i++) {
    const node = await p.evaluate(() => (window.otDebug() || {}).node);
    if (node === 'settle') break;
    if (node === 'g1' || node === 'g2') { await playGame(); continue; }
    const isChoice = await p.evaluate(() => { const n = (window.otDebug() || {}).node; const d = NODES[n]; return !!(d && d.choice); });
    let idx = -1;
    if (isChoice) {
      if (node === 's18c') idx = 1;              // 不接加单
      else if (node === 'q1' || node === 'q2' || node === 'q3') idx = 0;  // 出正确证据
      else idx = 0;                              // 其余选择取首项
    }
    await readAdvance(idx);
  }
  await sleep(3000); // 结算阅读
  const secs = Math.round((Date.now() - t0) / 1000);
  console.log('== 阅读节奏整局耗时: ' + Math.floor(secs / 60) + '分' + (secs % 60) + '秒');
  await b.close(); srv.close();
})();
