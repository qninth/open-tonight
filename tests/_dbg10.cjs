// debug: g1 卡点
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = 'C:/Users/15/work/open-tonight';
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8941);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if(m.type()==='error') errs.push('console: '+m.text()); });
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8941/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(400);
  const adv = async (i) => {
    await p.waitForFunction(()=>{ const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:8000});
    await sleep(120);
    await p.evaluate((k)=>{ const bs=[...document.querySelectorAll('#acts .btn')]; (k===-1?bs[bs.length-1]:bs[k]).click(); }, i);
    await sleep(200);
    const n = await p.evaluate(()=>S.node);
    console.log('-> node:', n);
  };
  await adv(-1); await adv(-1); await adv(-1);
  await adv(0); await adv(-1); await adv(-1);
  await sleep(800);
  const mg = await p.evaluate(() => ({hasMg: !!window.__mg, node: S.node, gridN: document.querySelectorAll('.mt').length, dishN: document.querySelectorAll('.dish').length}));
  console.log('g1 state:', JSON.stringify(mg));
  console.log('errors:', errs.length ? errs : '(none)');
  await b.close(); srv.close();
})();
