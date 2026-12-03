const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8973);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => console.log('ERR', String(e).slice(0,150)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8973/',{waitUntil:'load'});   // 非 fast！
  await p.waitForSelector('#cvStart'); await sleep(400);
  await p.click('#cvStart'); await sleep(400);
  const piOk = await p.$('#piOk'); if (piOk) { await piOk.click(); await sleep(400); }
  const adv = async (i) => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:12000});
    await sleep(500);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(500);
  };
  for (let i=0;i<6;i++) { console.log('pre-step', i, await p.evaluate(()=>S.node)); await adv(); }
  console.log('at choice', await p.evaluate(()=>S.node)); await adv(0);
  await adv(); console.log('after fb', await p.evaluate(()=>S.node));
  await adv(); console.log('after s04x', await p.evaluate(()=>S.node));
  await p.waitForFunction(()=>!!window.__mg,{timeout:10000});
  await sleep(900); // 等 ghost 完全消失
  const ghosts = await p.evaluate(() => document.querySelectorAll('.stghost').length);
  console.log('ghosts after settle:', ghosts);
  // 真实拖拽（模拟真人）
  const nodeNow = await p.evaluate(() => S.node);
  const trayInfo = await p.evaluate(() => ({
    dishCount: document.querySelectorAll('.dish').length,
    dishHTML: document.getElementById('mgTray') ? document.getElementById('mgTray').innerHTML.slice(0, 120) : 'NO_TRAY',
    hasMg: !!window.__mg
  }));
  console.log('nodeNow:', nodeNow, 'tray:', JSON.stringify(trayInfo));
  const dish = await p.$('.dish[data-t="1"]');
  const tgt = await p.$('.mt[data-t="1"]');
  console.log('dish/tgt found:', !!dish, !!tgt);
  const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
  console.log('dishBox', JSON.stringify(db), 'tblBox', JSON.stringify(tb));
  await p.mouse.move(db.x+db.width/2, db.y+db.height/2);
  await p.mouse.down();
  await p.mouse.move(tb.x+tb.width/2, tb.y+tb.height/2, {steps:10});
  await p.mouse.up();
  await sleep(600);
  const st = await p.evaluate(() => ({ served: window.__mg.served, firstServe: window.__mg.firstServe, ghosts: document.querySelectorAll('.stghost').length,
    trayScrollH: document.getElementById('mgTray').scrollHeight, trayClientH: document.getElementById('mgTray').clientHeight }));
  console.log('after drag:', JSON.stringify(st));
  // 检查按钮挡字：剧情屏底部
  await p.evaluate(()=>window.otFinishGame(true)); await sleep(500);
  await adv(); // s05
  const overlap = await p.evaluate(() => {
    const c = document.querySelector('#stage .copy'); const a = document.getElementById('acts');
    if (!c || !a) return 'none';
    const cr = c.getBoundingClientRect(); const ar = a.getBoundingClientRect();
    return {copyBottom: Math.round(cr.bottom), actsTop: Math.round(ar.top), overlapPx: Math.max(0, Math.round(cr.bottom - ar.top)),
      copyH: Math.round(cr.height), stageH: Math.round(document.getElementById('stage').clientHeight)};
  });
  console.log('story overlap:', JSON.stringify(overlap));
  await b.close(); srv.close();
})();
