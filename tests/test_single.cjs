// 单文件独立运行：无外部引用 + file:// 直开可用
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

(async () => {
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf-8');
  const ext = (html.match(/(?:src|href)\s*=\s*["'](https?:)?\/\//g) || []).length;
  assert(ext === 0, `存在外部引用 ${ext} 处（应全部内联）`);
  console.log('size:', (html.length / 1024 / 1024).toFixed(2), 'MB; external refs:', ext);

  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('file:///' + path.join(ROOT, 'index.html').replace(/\\/g, '/').replace(/^\//, ''));
  await p.waitForSelector('#cvStart', { timeout: 10000 });
  await p.click('#cvStart');
  await sleep(600);
  const piOk = await p.$('#piOk');
  if (piOk) { await piOk.click(); await sleep(500); }
  const st = await p.evaluate(() => ({ node: S.node, powered: typeof go === 'function' }));
  assert((st.node === 's00p1' || st.node === 's00') && st.powered, `file:// 直开异常: ${JSON.stringify(st)}`);
  assert(errs.length === 0, `file:// 下报错: ${errs}`);
  await b.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('SINGLE_FILE_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
