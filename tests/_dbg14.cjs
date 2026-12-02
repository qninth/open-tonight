const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = 'C:/Users/15/work/open-tonight';
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8950);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(String(e)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8950/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(250);
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(()=>{ const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:9000});
    await sleep(90);
    await p.evaluate((k)=>{ const bs=[...document.querySelectorAll('#acts .btn')]; (k===-1?bs[bs.length-1]:bs[k]).click(); }, i);
    await sleep(100);
  };
  for (let i=0;i<3;i++) await adv(-1);
  await adv(0); await adv(-1); await adv(-1);
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000});
  await p.evaluate(()=>window.otFinishGame(true)); await sleep(300);
  await adv(-1);
  await p.evaluate(()=>document.getElementById('hudMap').click());
  await sleep(600);
  const chips = await p.evaluate(()=>[...document.querySelectorAll('#map .ott-chip')].map(c=>({n:c.dataset.node,k:c.dataset.k,cls:c.className})));
  console.log('chips:', JSON.stringify(chips));
  const r = await p.evaluate(()=>{
    const el=[...document.querySelectorAll('#map .ott-chip')].find(c=>c.dataset.node==='s03'&&c.dataset.k==='b');
    if(!el) return 'NO_CHIP';
    el.click();
    return {confirm: getComputedStyle(document.getElementById('confirm')).display, hasJ: !!document.getElementById('jYes')};
  });
  console.log('click result:', JSON.stringify(r));
  console.log('errors:', errs);
  await b.close(); srv.close();
})();
