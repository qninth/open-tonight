const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8965);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8965/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000});
    await sleep(100);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(120);
  };
  for (let i=0;i<3;i++) await adv();
  await adv(0); await adv(); await adv();
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000});
  await p.evaluate(()=>window.otFinishGame(true)); await sleep(2500);
  await adv(); // s05
  const before = await p.evaluate(() => JSON.stringify(window.otDebug()));
  await p.evaluate(() => document.getElementById('hudMap').click());
  await sleep(400);
  await p.evaluate(() => { [...document.querySelectorAll('#map .ott-chip')].find(o => o.dataset.node==='s03' && o.dataset.k==='a').click(); });
  await sleep(300);
  await p.click('#jNo');
  await sleep(400);
  const after = await p.evaluate(() => JSON.stringify(window.otDebug()));
  if (before === after) { console.log('IDENTICAL'); }
  else {
    for (let i = 0; i < Math.min(before.length, after.length); i++) {
      if (before[i] !== after[i]) {
        console.log('DIFF at', i, ':', JSON.stringify(before.slice(Math.max(0,i-40), i+60)), '->', JSON.stringify(after.slice(Math.max(0,i-40), i+60)));
        break;
      }
    }
  }
  await b.close(); srv.close();
})();
