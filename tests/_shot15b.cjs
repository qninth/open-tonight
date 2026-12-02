const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8958);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8958/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(400);
  await p.click('#cvStart'); await sleep(500);
  // HUD 金币图标（对话屏）
  await p.evaluate(()=>window.otGoto('s05')); await sleep(700);
  await p.screenshot({path: path.join(__dirname,'shot_hud_coin.png')});
  // 结算页：造几笔账再进结算
  await p.evaluate(()=>{ window.otDebug && null; });
  await p.evaluate(()=>window.otGoto('s31')); await sleep(500);
  const adv = async () => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000}).catch(()=>{});
    await sleep(200);
    await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];if(bs.length)bs[bs.length-1].click();});
    await sleep(400);
  };
  await adv(); await adv(); // s32 pay1600, s33...
  for (let i=0;i<6;i++) await adv();
  await p.screenshot({path: path.join(__dirname,'shot_settle_v15.png')});
  console.log('SHOT15B_DONE');
  await b.close(); srv.close();
})();
