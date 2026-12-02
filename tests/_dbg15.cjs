const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = 'C:/Users/15/work/open-tonight';
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8951);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8951/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.evaluate(()=>document.getElementById('hudMap').click());
  await sleep(800);
  const m = await p.evaluate(() => {
    const out = [];
    document.querySelectorAll('#map .ott-node.dec').forEach(n => {
      const r = n.getBoundingClientRect();
      out.push({t: n.textContent.slice(0,6), top: Math.round(r.top), bottom: Math.round(r.bottom)});
    });
    const chips = [...document.querySelectorAll('#map .ott-chip')].slice(0,3).map(c => {
      const r = c.getBoundingClientRect();
      return {t: c.textContent.slice(0,5), top: Math.round(r.top), bottom: Math.round(r.bottom)};
    });
    return {decs: out, chips: chips};
  });
  console.log(JSON.stringify(m));
  await b.close(); srv.close();
})();
