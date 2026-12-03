const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8975);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('ERR', String(e).slice(0,200)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8975/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvClear'); await sleep(400);
  await p.click('#cvClear'); await sleep(300);
  console.log('step1 text:', (await p.evaluate(() => document.getElementById('confirm').textContent)).slice(0,40));
  const hasClYes = await p.$('#clYes'); console.log('clYes?', !!hasClYes);
  if (hasClYes) {
    console.log('onclick bound?', await p.evaluate(() => typeof document.getElementById('clYes').onclick));
    await p.evaluate(() => document.getElementById('clYes').click());
    await sleep(400);
  }
  console.log('step2 text:', (await p.evaluate(() => document.getElementById('confirm').textContent)).slice(0,40));
  const hasCl2 = await p.$('#cl2Yes'); console.log('cl2Yes?', !!hasCl2);
  await b.close(); srv.close();
})();
