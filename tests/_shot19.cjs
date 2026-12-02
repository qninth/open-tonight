const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8972);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  // 1) 开局承诺弹框（非 fast）
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8972/',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(500);
  await p.click('#cvStart'); await sleep(600);
  await p.screenshot({path: path.join(__dirname,'shot_intro.png')});
  await p.evaluate(()=>{ document.getElementById('piOk').click(); }); await sleep(800);
  await p.close();
  // 2) 上菜屏俯视桌+盘子（fast）
  const p2 = await b.newPage();
  p2.on('pageerror', e => console.log('P2ERR', String(e).slice(0,200)));
  await p2.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p2.goto('http://127.0.0.1:8972/?fast=1',{waitUntil:'load'});
  await p2.evaluate(() => localStorage.clear());
  await p2.reload({waitUntil:'load'});
  await p2.waitForSelector('#cvStart'); await sleep(300);
  await p2.click('#cvStart'); await sleep(300);
  const adv = async (i) => {
    await p2.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000});
    await sleep(120);
    await p2.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(150);
  };
  for (let i=0;i<10;i++) {
    const node = await p2.evaluate(() => S.node);
    console.log('step', i, 'node=', node);
    if (node === 'g1' || node === 's03' && i > 5) break;
    await adv(i === 6 ? 0 : undefined);
  }
  await adv(0); await adv(); await adv(); await adv();
  await p2.waitForFunction(()=>!!window.__mg,{timeout:8000}); await sleep(800);
  // 拖一桌上菜，看落盘后的圆桌
  await p2.evaluate(()=>{ window.otGoto('g1'); }); await sleep(700);
  const dish = await p2.$('.dish[data-t="1"]');
  const tgt = await p2.$('.mt[data-t="1"]');
  if (dish && tgt) {
    const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
    await p2.mouse.move(db.x+db.width/2, db.y+db.height/2);
    await p2.mouse.down();
    await p2.mouse.move(tb.x+tb.width/2, tb.y+tb.height/2, {steps:8});
    await p2.mouse.up(); await sleep(400);
  }
  await p2.screenshot({path: path.join(__dirname,'shot_topdown.png')});
  // 3) 滚动检查
  const sc = await p2.evaluate(() => ({docH: document.documentElement.scrollHeight, winH: window.innerHeight, stageScroll: document.getElementById('stage').scrollHeight, stageClient: document.getElementById('stage').clientHeight}));
  console.log('scrollcheck', JSON.stringify(sc));
  console.log('SHOT19_DONE');
  await p2.close(); await b.close(); srv.close();
})();
