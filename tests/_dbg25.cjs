const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8976);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('PAGEERR', String(e).slice(0,200)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8976/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(400);
  const clickLast = () => p.evaluate(() => { const bs=[...document.querySelectorAll('#acts .btn')]; if(bs.length) bs[bs.length-1].click(); });
  for (let i=0;i<6;i++) { await clickLast(); await sleep(300); }
  console.log('node after 6:', await p.evaluate(()=>S.node));
  await sleep(1500);
  const st = await p.evaluate(() => ({
    node: S.node,
    btnCount: document.querySelectorAll('#acts .btn').length,
    onclicks: [...document.querySelectorAll('#acts .btn')].map(x => typeof x.onclick),
    actsHTML: document.getElementById('acts').innerHTML.slice(0,80)
  }));
  console.log('s03 state:', JSON.stringify(st));
  await b.close(); srv.close();
})();
