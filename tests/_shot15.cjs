const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8956);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8956/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(500);
  await p.click('#cvStart'); await sleep(500);
  const adv = async (i) => {
    await p.waitForFunction(() => { const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:9000});
    await sleep(250);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(320);
  };
  for (let i=0;i<3;i++) await adv(); // -> s03 选项屏
  await p.screenshot({path: path.join(__dirname,'shot_v15_opts.png')});
  await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];bs[0].click();}); // 付800
  await sleep(130);
  await p.screenshot({path: path.join(__dirname,'shot_v15_pay.png')});
  await sleep(260);
  await p.screenshot({path: path.join(__dirname,'shot_v15_pay2.png')});
  // 到账（结算前 s31 gain 4800）→ 用 goto 钩子直接跳 s30 触发？s31 onEnter 有 gain
  await p.evaluate(()=>window.otGoto('s31'));
  await sleep(160);
  await p.screenshot({path: path.join(__dirname,'shot_v15_gain.png')});
  console.log('SHOT15_DONE');
  await b.close(); srv.close();
})();
