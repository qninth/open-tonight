// 线上端到端冒烟：两个部署 URL 各跑开局核心路径 + pageerror 监听
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const URLS = [
  'http://120.78.2.102:7880/open-tonight/?fast=1',
  'https://qninth.github.io/open-tonight/?fast=1',
];

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  let bad = 0;
  for (const u of URLS) {
    const p = await b.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push(String(e)));
    await p.setViewport({ width: 390, height: 844 });
    await p.goto(u, { waitUntil: 'load', timeout: 30000 });
    await p.waitForSelector('#cvStart', { timeout: 15000 });
    await p.evaluate(() => localStorage.removeItem('ot_save'));
    await p.reload({ waitUntil: 'load' });
    await p.click('#cvStart');
    const click = async (idx) => {
      await p.waitForFunction(() => {
        const bs = document.querySelectorAll('#acts .btn');
        return bs.length > 0 && [...bs].some(x => x.onclick);
      }, { timeout: 9000 });
      await sleep(250);
      await p.evaluate((i) => {
        const bs = [...document.querySelectorAll('#acts .btn')];
        (i === -1 ? bs[bs.length - 1] : bs[i]).click();
      }, idx);
      await sleep(300);
    };
    await click(-1); // s00 身份卡
    await click(-1); // s01
    await click(-1); // s02
    await click(0);  // C1 当面付钱
    await click(-1); // fb
    await click(-1); // s04x 动机桥
    await p.waitForFunction(() => !!window.__mg, { timeout: 8000 });
    await p.evaluate(() => window.otFinishGame(true));
    await sleep(400);
    const st = await p.evaluate(() => ({ node: S.node, cash: S.cash, img: (document.querySelector('#stage img.scene')||{}).src ? document.querySelector('#stage img.scene').src.slice(0, 30) : null }));
    const ok = st.node === 's05' && st.cash === 2200 && errs.length === 0 && st.img;
    if (!ok) bad++;
    console.log(`${ok ? 'PASS' : 'FAIL'} ${u} node=${st.node} cash=${st.cash} img=${st.img} errors=${errs.length ? errs : 0}`);
    await p.close();
  }
  await b.close();
  process.exit(bad ? 1 : 0);
})();
