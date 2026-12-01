// Visual smoke: play AAA path, screenshot cover/b1/kitchen/settle/hook
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const OUT = __dirname;
const srv = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
}).listen(8933);

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 2 });
  await p.goto('http://127.0.0.1:8933/', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart');
  await sleep(800);
  await p.screenshot({ path: path.join(OUT, 'shot_cover.png') });

  const click = async (idx) => {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 9000 });
    await sleep(300);
    await p.evaluate((i) => {
      const bs = [...document.querySelectorAll('#acts .btn')];
      (i === -1 ? bs[bs.length - 1] : bs[i]).click();
    }, idx);
    await sleep(350);
  };

  await p.click('#cvStart');
  await sleep(500);
  await p.waitForFunction(() => document.querySelectorAll('#acts .btn').length > 0, { timeout: 8000 });
  await sleep(1100); // 等文案动画
  await p.screenshot({ path: path.join(OUT, 'shot_b1.png') });

  await click(0);   // 付800
  await click(-1);  // fb
  await click(-1);  // b2
  await click(0);   // 加价补货
  await click(-1);  // fb
  await click(-1);  // b4 后厨
  await sleep(900);
  await p.screenshot({ path: path.join(OUT, 'shot_kitchen.png') });
  await click(-1);  // b5
  await click(0);   // 结欠薪
  await click(-1);  // fb
  await click(-1);  // b7
  await click(-1);  // b8
  await click(-1);  // b9 -> settle
  await sleep(1400);
  await p.screenshot({ path: path.join(OUT, 'shot_settle_top.png') });
  await p.evaluate(() => { document.getElementById('stage').scrollTop = 99999; });
  await sleep(800);
  await p.screenshot({ path: path.join(OUT, 'shot_settle_end.png') });
  await click(-1);  // 看看明早 -> b10
  await sleep(1200);
  await p.evaluate(() => { document.getElementById('stage').scrollTop = 99999; });
  await sleep(400);
  await p.screenshot({ path: path.join(OUT, 'shot_hook.png') });
  console.log('node:', await p.evaluate(() => S.node), 'cash:', await p.evaluate(() => S.cash));
  await b.close();
  srv.close();
  console.log('SHOTS_DONE');
})();
