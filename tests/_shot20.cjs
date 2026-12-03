const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8974);
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:390,height:844,deviceScaleFactor:2});
  await p.goto('http://127.0.0.1:8974/',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(800);
  await p.screenshot({path: path.join(__dirname,'shot_cover20.png')});
  // 按钮/文字位置核验
  const geo = await p.evaluate(() => {
    const h1 = document.querySelector('.cv-title h1').getBoundingClientRect();
    const btn = document.getElementById('cvStart').getBoundingClientRect();
    const map = document.getElementById('cvMap').getBoundingClientRect();
    const clear = document.getElementById('cvClear').getBoundingClientRect();
    const img = document.querySelector('.nightbg img');
    return { h1: [Math.round(h1.top), Math.round(h1.bottom)], btnTop: Math.round(btn.top), btnH: Math.round(btn.height),
      mapTop: Math.round(map.top), clearTop: Math.round(clear.top), imgLoaded: img.complete && img.naturalWidth > 0 };
  });
  console.log('cover geo:', JSON.stringify(geo));
  await p.click('#cvStart'); await sleep(600);
  await p.screenshot({path: path.join(__dirname,'shot_intro20.png')});
  const ok = await p.evaluate(() => !!document.getElementById('piOk'));
  console.log('intro shown:', ok);
  await b.close(); srv.close();
})();
