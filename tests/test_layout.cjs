// 排版探针：无横向溢出 + 关键元素在视口内 + 立绘真实加载（非占位）
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http'); const fs = require('fs'); const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req,res)=>{ res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}); res.end(fs.readFileSync(path.join(ROOT,'index.html'))); }).listen(8935);
const fails = [];
function assert(c,m){ if(!c) fails.push(m); }
(async () => {
  const b = await puppeteer.launch({headless:'new',args:['--no-sandbox']});
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({width:390,height:844});
  await p.goto('http://127.0.0.1:8935/?fast=1',{waitUntil:'load'});
  await p.waitForSelector('#cvStart'); await sleep(300);

  // 封面
  let m = await p.evaluate(() => ({
    hscroll: document.documentElement.scrollWidth > window.innerWidth + 1,
    start: (()=>{const r=document.getElementById('cvStart').getBoundingClientRect();return r.bottom<=window.innerHeight+1&&r.width>100})(),
  }));
  assert(!m.hscroll, '封面横向溢出'); assert(m.start, '封面开始按钮越界');

  const adv = async (i) => {
    await p.waitForFunction(()=>{ const bs=document.querySelectorAll('#acts .btn'); return bs.length>0 && [...bs].some(x=>x.onclick); },{timeout:8000});
    await sleep(150);
    await p.evaluate((k)=>{ const bs=[...document.querySelectorAll('#acts .btn')]; (k===-1?bs[bs.length-1]:bs[k]).click(); }, i);
    await sleep(150);
  };
  await p.click('#cvStart'); await sleep(300);
  for (let i = 0; i < 5; i++) await adv(-1);
  // 立绘加载检查（s02 有 债主 发言）
  m = await p.evaluate(() => {
    const avs = [...document.querySelectorAll('.copy .dlg .av')];
    return {count: avs.length, ok: avs.every(a => a.complete && a.naturalWidth > 0)};
  });
  assert(m.count >= 1, 's02 未渲染立绘'); assert(m.ok, '立绘加载失败');

  await adv(0); await adv(-1); await adv(-1); await adv(-1); // C1 fb s04x -> g1
  // 小游戏
  await p.waitForFunction(()=>!!window.__mg,{timeout:8000}); await sleep(400);
  m = await p.evaluate(() => {
    const grid = document.querySelector('.mg-grid');
    const cards = document.querySelectorAll('.dish');
    const bar = document.querySelector('.mg-bar');
    const gr = grid.getBoundingClientRect();
    return {
      tables: document.querySelectorAll('.mt').length,
      dishes: cards.length,
      barVisible: bar && bar.getBoundingClientRect().width > 50,
      inView: gr.bottom <= window.innerHeight + 1,
      hscroll: document.documentElement.scrollWidth > window.innerWidth + 1,
      cols: getComputedStyle(grid).gridTemplateColumns.split(' ').length
    };
  });
  assert(m.tables === 12, `桌子数 ${m.tables} ≠ 12`);
  assert(m.dishes === 3, `菜盘数 ${m.dishes} ≠ 3`);
  assert(m.barVisible, '计时条不可见');
  assert(m.inView, '桌子网格越出视口');
  assert(!m.hscroll, '小游戏横向溢出');
  assert(m.cols === 4, `网格 ${m.cols} 列 ≠ 4`);
  await p.evaluate(()=>window.otFinishGame(true)); await sleep(400);

  // s05 对话立绘（刘顺/老太太）+ 三选项按钮（s09 处有 3 个）
  for (let i=0;i<4;i++) await adv(-1);
  m = await p.evaluate(() => {
    const btns = [...document.querySelectorAll('#acts .btn')];
    return {btns: btns.length, sameStyle: btns.every(b=>!b.classList.contains('dangerbtn')), inView: btns.every(b=>{const r=b.getBoundingClientRect();return r.bottom<=window.innerHeight+1})};
  });
  assert(m.btns === 3, `s09 按钮数 ${m.btns} ≠ 3`);
  assert(m.sameStyle, '死局按钮仍有特殊样式（应与其它一致）');
  assert(m.inView, '选项按钮越界');

  // 路线图
  await p.evaluate(()=>{ document.getElementById('cover').style.display='flex'; });
  await p.evaluate(()=>{ window.renderMap(); });
  await sleep(200);
  m = await p.evaluate(() => ({
    shown: getComputedStyle(document.getElementById('map')).display === 'block',
    hasLegend: document.getElementById('map').textContent.includes('本局') && document.getElementById('map').textContent.includes('未走过')
  }));
  assert(m.shown, '路线图未显示'); assert(m.hasLegend, '路线图缺阵营图例');

  await b.close(); srv.close();
  console.log('pageerrors:', errs.length ? errs : '(none)');
  if (fails.length) { console.log('FAILED:'); fails.forEach(f=>console.log(' ✗ '+f)); process.exit(1); }
  console.log('LAYOUT_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
