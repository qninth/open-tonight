// 文本适配审计：遍历所有故事屏 × 双视口，找出 stage 内容超高的屏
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
}).listen(8977);
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  const results = [];
  for (const vp of [[390, 844], [320, 640]]) {
    await p.setViewport({ width: vp[0], height: vp[1] });
    await p.goto('http://127.0.0.1:8977/?fast=1', { waitUntil: 'load' });
    await p.waitForSelector('#cvStart'); await sleep(400);
    await p.click('#cvStart'); await sleep(300);
    const piOk = await p.$('#piOk'); if (piOk) { await piOk.click(); await sleep(300); }
    const nodes = await p.evaluate(() => Object.keys(NODES).filter(n => {
      const nd = NODES[n];
      return !nd.game && !nd.settle && !nd.death && !nd.failcard && !nd.cover && n !== 'b10';
    }));
    for (const n of nodes) {
      await p.evaluate((k) => window.otGoto(k), n);
      await sleep(160);
      const r = await p.evaluate(() => {
        const st = document.getElementById('stage');
        const copy = document.querySelector('#stage .copy');
        const acts = document.getElementById('acts');
        return {
          over: st.scrollHeight - st.clientHeight,
          sh: st.scrollHeight, ch: st.clientHeight,
          copyBottom: copy ? Math.round(copy.getBoundingClientRect().bottom) : null,
          actsTop: Math.round(acts.getBoundingClientRect().top)
        };
      });
      if (r.over > 0 || (r.copyBottom !== null && r.copyBottom > r.actsTop)) {
        results.push(`${vp[0]}x${vp[1]} ${n}: over=${r.over}px copyBottom=${r.copyBottom} actsTop=${r.actsTop}`);
      }
    }
  }
  console.log(results.length ? 'OVERFLOW SCREENS:\n' + results.join('\n') : 'ALL FIT');
  await b.close(); srv.close();
})();
