// debug: click through one path with per-step logging
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DIST = path.join(__dirname, '..', 'dist');
const srv = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(DIST, 'index.html')));
}).listen(8931);

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8931/', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart');
  await sleep(300);
  await p.click('#cvStart');
  await sleep(500);
  const steps = [0, undefined, undefined, 0, undefined, undefined, undefined, 0, undefined, undefined, undefined, undefined];
  for (let i = 0; i < steps.length; i++) {
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(b => b.onclick);
    }, { timeout: 9000 }).catch(e => console.log('step', i, 'WAIT TIMEOUT'));
    await sleep(250);
    const bs = await p.$$('#acts .btn');
    const idx = steps[i] === undefined ? bs.length - 1 : steps[i];
    const nodeNow = await p.evaluate(() => S.node);
    const labels = await p.evaluate(() => [...document.querySelectorAll('#acts .btn')].map(b => b.textContent.slice(0, 12)));
    console.log('step ' + i + ': node=' + nodeNow + ' buttons=' + bs.length + ' click=' + idx + ' labels=' + JSON.stringify(labels));
    await bs[idx].click();
    await sleep(300);
  }
  await sleep(1200);
  const st = await p.evaluate(() => ({ node: S.node, cash: S.cash, settled: !!S._settled, ledger: S.ledger.map(l => l.t) }));
  console.log('FINAL:', JSON.stringify(st, null, 1));
  console.log('stage html len:', await p.evaluate(() => document.getElementById('stage').innerHTML.length));
  console.log('has .endv:', await p.evaluate(() => !!document.querySelector('.endv')));
  console.log('errors:', errs.length ? errs : '(none)');
  await p.screenshot({ path: 'C:/Users/15/work/open-tonight/tests/debug_settle.png' });
  await b.close();
  srv.close();
})();
