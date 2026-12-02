const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = 'C:/Users/15/work/open-tonight';
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8949);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8949/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(()=>{ const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:9000});
    await sleep(100);
    await p.evaluate((k)=>{ const bs=[...document.querySelectorAll('#acts .btn')]; (k===-1?bs[bs.length-1]:bs[k]).click(); }, i);
    await sleep(110);
  };
  for (let i=0;i<3;i++) await adv(-1);
  await adv(0); await adv(-1); await adv(-1);
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000});
  await p.evaluate(()=>window.otFinishGame(true)); await sleep(400);
  for (let i=0;i<4;i++) await adv(-1);
  await adv(0); await adv(-1);
  for (let i=0;i<4;i++) await adv(-1);
  await adv(0); await adv(-1);
  for (let i=0;i<5;i++) await adv(-1);
  await adv(0); // 接单
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000});
  const info = await p.evaluate(() => ({
    dishes: [...document.querySelectorAll('.dish')].map(d => ({t:d.dataset.t, b:d.dataset.batch, disp:d.style.display, done:d.classList.contains('done')})),
    trayRect: (()=>{const r=document.getElementById('mgTray').getBoundingClientRect(); return [r.top,r.bottom]})(),
    gridRect: (()=>{const r=document.querySelector('.mg-grid').getBoundingClientRect(); return [r.top,r.bottom]})(),
    stageRect: (()=>{const r=document.getElementById('stage').getBoundingClientRect(); return [r.top,r.bottom]})()
  }));
  console.log(JSON.stringify(info, null, 1));
  await b.close(); srv.close();
})();
