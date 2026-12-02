const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8961);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8961/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(300);
  await p.evaluate(()=>window.otGoto('s31'));
  for (const d of [100,300,600,1000,1600,2400]) {
    await sleep(d);
    const n = await p.evaluate(()=>document.querySelector('#stage .copy').innerText.replace(/\n+/g,'').length);
    console.log('t+', d, 'len', n);
  }
  await b.close(); srv.close();
})();
