const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8959);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8959/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(400);
  await p.click('#cvStart'); await sleep(400);
  await p.evaluate(()=>window.otGoto('s05')); await sleep(600);
  await p.screenshot({path: path.join(__dirname,'shot_hud2.png')});
  // 直接结算：跳 s31 → 一路点，直到 node=settle
  await p.evaluate(()=>window.otGoto('s31')); await sleep(400);
  for (let i=0;i<12;i++) {
    const node = await p.evaluate(()=>window.otDebug().node);
    if (node === 'settle') break;
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:8000}).catch(()=>{});
    await sleep(150);
    await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];if(bs.length)bs[bs.length-1].click();});
    await sleep(350);
  }
  await sleep(1600);
  await p.screenshot({path: path.join(__dirname,'shot_settle2.png')});
  console.log('node=', await p.evaluate(()=>window.otDebug().node));
  await b.close(); srv.close();
})();
