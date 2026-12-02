const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = 'C:/Users/15/work/open-tonight';
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8947);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8947/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(600);
  await p.screenshot({path: path.join(ROOT,'tests','s12_cover.png')});
  await p.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p.waitForFunction(()=>{ const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:8000});
    await sleep(120);
    await p.evaluate((k)=>{ const bs=[...document.querySelectorAll('#acts .btn')]; (k===-1?bs[bs.length-1]:bs[k]).click(); }, i);
    await sleep(100);
  };
  for (let i=0;i<3;i++) await adv(-1);
  await adv(0);
  await sleep(300);
  await p.evaluate(()=>document.getElementById('hudMap').click());
  await sleep(900);
  await p.screenshot({path: path.join(ROOT,'tests','s12_tree.png')});
  await b.close(); srv.close();
  console.log('SHOTS_DONE');
})();
