// v0.20.1 文本可见性：主流屏零裁切 + 小屏可滚动（用户报"按钮挡字/字幕划不动"）
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8978);
const fails = []; const assert=(c,m)=>{ if(!c) fails.push(m); };
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  // 1) 主流屏 390×844：所有故事屏零裁切
  {
    const p = await b.newPage();
    p.on('pageerror', e => fails.push(String(e)));
    await p.setViewport({width:390,height:844});
    await p.goto('http://127.0.0.1:8978/?fast=1',{waitUntil:'load'});
    await p.waitForSelector('#cvStart'); await sleep(300);
    await p.click('#cvStart'); await sleep(300);
    const nodes = await p.evaluate(() => Object.keys(NODES).filter(n => {
      const nd = NODES[n];
      return !nd.game && !nd.settle && !nd.death && !nd.failcard && !nd.cover && n !== 'b10';
    }));
    let bad = 0;
    for (const n of nodes) {
      await p.evaluate(k => window.otGoto(k), n); await sleep(130);
      const over = await p.evaluate(() => document.getElementById('stage').scrollHeight - document.getElementById('stage').clientHeight);
      if (over > 4) { bad++; if (bad <= 3) fails.push(`390 屏 ${n} 裁切 ${over}px`); }
    }
    assert(bad === 0, `390×844 有 ${bad} 屏裁切`);
    await p.close();
  }
  // 2) 小屏 320×640：可滚动（划得动）且 body 不滚（整页稳定）
  {
    const p = await b.newPage();
    p.on('pageerror', e => fails.push(String(e)));
    await p.setViewport({width:320,height:640});
    await p.goto('http://127.0.0.1:8978/?fast=1',{waitUntil:'load'});
    await p.waitForSelector('#cvStart'); await sleep(300);
    await p.click('#cvStart'); await sleep(300);
    await p.evaluate(() => window.otGoto('s31')); await sleep(300);
    const t = await p.evaluate(() => {
      const st = document.getElementById('stage');
      const canScroll = st.scrollHeight > st.clientHeight;
      st.scrollTop = 40;
      const scrolled = st.scrollTop > 0;
      const bodyNoScroll = document.documentElement.scrollHeight <= window.innerHeight + 1;
      return { canScroll, scrolled, bodyNoScroll, over: st.scrollHeight - st.clientHeight };
    });
    assert(t.canScroll && t.scrolled, `320 屏 s31 划不动 canScroll=${t.canScroll} scrolled=${t.scrolled}`);
    assert(t.bodyNoScroll, '整页出现滚动条');
    await p.close();
  }
  // 3) 拖拽在 overflow:auto 的 stage 里仍工作
  {
    const p = await b.newPage();
    p.on('pageerror', e => fails.push(String(e)));
    await p.setViewport({width:320,height:640});
    await p.goto('http://127.0.0.1:8978/?fast=1',{waitUntil:'load'});
    await p.evaluate(() => localStorage.clear());
    await p.reload({waitUntil:'load'});
    await p.waitForSelector('#cvStart'); await sleep(300);
    await p.click('#cvStart'); await sleep(300);
    for (let i=0;i<6;i++){ await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000}); console.log('fit walk', i, await p.evaluate(()=>S.node)); await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];bs[bs.length-1].click();}); await sleep(130);}
    await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];bs[0].click();}); await sleep(200);
    await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];bs[bs.length-1].click();}); await sleep(200);
    await p.evaluate(()=>{const bs=[...document.querySelectorAll('#acts .btn')];bs[bs.length-1].click();}); await sleep(200);
    await p.waitForFunction(()=>!!window.__mg,{timeout:9000}); await sleep(700);
    const dish = await p.$('.dish[data-t="1"]'); const tgt = await p.$('.mt[data-t="1"]');
    const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
    await p.mouse.move(db.x+db.width/2, db.y+db.height/2);
    await p.mouse.down();
    await p.mouse.move(tb.x+tb.width/2, tb.y+tb.height/2, {steps:8});
    await p.mouse.up(); await sleep(400);
    const served = await p.evaluate(() => window.__mg.served);
    assert(served >= 1, `320 屏拖拽失败 served=${served}`);
    await p.close();
  }
  await b.close(); srv.close();
  if (fails.length) { console.log('FAIL', fails); process.exit(1); }
  console.log('TEXTFIT_PASS');
})();
