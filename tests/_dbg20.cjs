const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8969);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8969/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000});
    await sleep(100);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(140);
  };
  for (let i=0;i<6;i++) await adv();
  await adv(0); await adv(); await adv(); await adv();
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000}); await sleep(600);
  const bar = await p.evaluate(() => {
    const el = document.getElementById('mgPromise');
    return el ? {text: el.textContent, disp: getComputedStyle(el).display, rectH: el.getBoundingClientRect().height} : 'NO_EL';
  });
  const marks = await p.evaluate(() => [...document.querySelectorAll('.mt.promise')].map(m => m.dataset.t));
  const pr = await p.evaluate(() => (window.otDebug().promises || []));
  console.log('bar=', JSON.stringify(bar), 'marks=', JSON.stringify(marks), 'promises=', JSON.stringify(pr));
  await p.screenshot({path: path.join(__dirname,'shot_promise_bar.png')});
  await b.close(); srv.close();
})();
