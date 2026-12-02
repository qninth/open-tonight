const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8966);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('PAGEERROR', String(e).slice(0,200)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8966/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(400);
  for (let i = 0; i < 10; i++) {
    const node = await p.evaluate(() => (window.otDebug()||{}).node);
    const btns = await p.evaluate(() => [...document.querySelectorAll('#acts .btn')].map(x=>x.textContent.trim().slice(0,12)));
    console.log(i, 'node=', node, 'btns=', JSON.stringify(btns));
    if (!btns.length) { await sleep(400); continue; }
    await p.evaluate(() => { const bs=[...document.querySelectorAll('#acts .btn')]; if(bs.length) bs[bs.length-1].click(); });
    await sleep(250);
  }
  await b.close(); srv.close();
})();
