const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8967);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('PAGEERROR', String(e).slice(0,200)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8967/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(400);
  const adv = async (i) => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:8000});
    await sleep(100);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(150);
  };
  for (let i=0;i<5;i++) await adv();
  console.log('after5 node=', await p.evaluate(()=>S.node));
  const avs = await p.evaluate(() => {
    const a = [...document.querySelectorAll('.copy .dlg .av')];
    return {count: a.length, ok: a.every(x => x.complete && x.naturalWidth > 0)};
  });
  console.log('avatars', JSON.stringify(avs));
  await adv(0);
  console.log('after adv0 node=', await p.evaluate(()=>S.node));
  await adv(-1);
  console.log('after adv-1 node=', await p.evaluate(()=>S.node));
  await adv(-1);
  console.log('after adv-1(2) node=', await p.evaluate(()=>S.node), 'mg=', await p.evaluate(()=>!!window.__mg));
  await b.close(); srv.close();
})();
