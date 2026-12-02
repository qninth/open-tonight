const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8970);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('PAGEERROR', String(e).slice(0,300)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8970/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.evaluate(()=>window.otGoto('g1'));
  await sleep(800);
  const info = await p.evaluate(() => ({
    hasWrap: !!document.querySelector('.mg'),
    ids: [...document.querySelectorAll('.mg *')].map(e => e.id || e.className).slice(0, 12),
    promiseEl: !!document.getElementById('mgPromise')
  }));
  console.log(JSON.stringify(info));
  await b.close(); srv.close();
})();
