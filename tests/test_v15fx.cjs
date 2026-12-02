// v15 金钱反馈：飘字不遮静音键、金币层在文字下、金额徽标存在
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8957);
const fails = []; const assert=(c,m)=>{ if(!c) fails.push(m); };
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8957/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);
  await p.click('#cvStart'); await sleep(400);
  const adv = async (i) => {
    await p.waitForFunction(()=>{const bs=document.querySelectorAll('#acts .btn');return bs.length>0&&[...bs].some(x=>x.onclick);},{timeout:9000});
    await sleep(120);
    await p.evaluate(k=>{const bs=[...document.querySelectorAll('#acts .btn')];(k===-1||k===undefined?bs[bs.length-1]:bs[k]).click();}, i===undefined?-1:i);
    await sleep(150);
  };
  for (let i=0;i<6;i++) await adv();
  // 选项屏：金额徽标
  const px = await p.evaluate(()=>[...document.querySelectorAll('#acts .btn .sub b.px')].map(e=>e.textContent));
  assert(px.length >= 2, '选项金额徽标未渲染: ' + JSON.stringify(px));
  // 触发付款，检查飘字与静音键 bbox
  await p.evaluate(()=>{document.querySelectorAll('#acts .btn')[0].click();});
  await sleep(200);
  const r = await p.evaluate(()=>{
    const d = document.getElementById('delta').getBoundingClientRect();
    const m = document.getElementById('hudMute').getBoundingClientRect();
    const inter = !(d.right <= m.left || d.left >= m.right || d.bottom <= m.top || d.top >= m.bottom);
    const coins = document.querySelectorAll('.coinfly .coin').length;
    const z = getComputedStyle(document.querySelector('.coinfly')).zIndex;
    return {inter, coins, z, dtop: Math.round(d.top), mtop: Math.round(m.top)};
  });
  assert(!r.inter, `飘字与静音键重叠 (delta.top=${r.dtop}, mute.top=${r.mtop})`);
  assert(r.coins >= 3, '付款金币粒子未生成: ' + r.coins);
  assert(parseInt(r.z) <= 10, '金币层层级过高会压文字: z=' + r.z);
  await sleep(900);
  await b.close(); srv.close();
  if (fails.length) { console.log('FAIL', fails); process.exit(1); }
  console.log('V15FX_PASS');
})();
