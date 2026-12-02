// 树组件重叠审计：所有节点/胶囊两两 bbox 不相交（汇合圆点除外）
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
}).listen(8952);
(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8952/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.evaluate(() => document.getElementById('hudMap').click());
  await sleep(900);
  const res = await p.evaluate(() => {
    const els = [...document.querySelectorAll('#map .ott-node, #map .ott-chip')];
    const rs = els.map(e => {
      const r = e.getBoundingClientRect();
      return { t: e.textContent.slice(0, 8), l: r.left, tp: r.top, rr: r.right, b: r.bottom };
    });
    const ov = [];
    for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
      const a = rs[i], c = rs[j];
      if (!(a.rr <= c.l + 1 || a.l >= c.rr - 1 || a.b <= c.tp + 1 || a.tp >= c.b - 1)) {
        ov.push(a.t + ' × ' + c.t);
      }
    }
    const wrap = document.querySelector('#treeWrap').getBoundingClientRect();
    const out = rs.filter(r => r.l < wrap.left - 1 || r.rr > wrap.right + 1).map(r => r.t);
    return { count: rs.length, overlaps: ov, clipped: out };
  });
  console.log('nodes:', res.count, '| overlaps:', res.overlaps.length ? res.overlaps : '(none)', '| clipped:', res.clipped.length ? res.clipped : '(none)');
  await b.close(); srv.close();
  if (res.overlaps.length || res.clipped.length) process.exit(1);
  console.log('OTREE_AUDIT_PASS');
})();
