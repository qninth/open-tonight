// open-tonight v0.1 全路径回归：8 条选择路径 + 存档恢复 + ?reset 钩子 + 重开确认
// 真实点击驱动（激活链真实），断言从游戏症状推导（终局现金/结局标题/钩子行/账本守恒）
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));

const ROOT = path.join(__dirname, '..');
const PORT = 8930;
const URL = `http://127.0.0.1:${PORT}/`;
const srv = http.createServer((req, res) => {
  try {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
  } catch (e) { res.writeHead(404); res.end(); }
}).listen(PORT);

const fails = [];
const errors = [];
function assert(cond, msg) { if (!cond) fails.push(msg); }

// 路径 = C1,C2,C3 各选 A/B
const EXPECT = {
  AAA: { cash: 4100, tier: '街坊认你了' },
  AAB: { cash: 4340, tier: '有回头客' },
  ABA: { cash: 4400, tier: '有回头客' },
  ABB: { cash: 4640, tier: '街坊记住了' },
  BAA: { cash: 3900, tier: '街坊认你了' },
  BAB: { cash: 4140, tier: '有回头客' },
  BBA: { cash: 4200, tier: '有回头客' },
  BBB: { cash: 4440, tier: '街坊记住了' },
};

async function attach(p) {
  p.on('pageerror', e => errors.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
}

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  await attach(p);
  await p.goto(URL, { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(300);
  await p.click('#cvStart');
  await sleep(400);
  return { p, ctx };
}

async function advance(p, choiceIdx) {
  await p.waitForFunction(() => {
    const bs = document.querySelectorAll('#acts .btn');
    return bs.length > 0 && [...bs].some(b => b.onclick);
  }, { timeout: 9000 });
  await sleep(300);
  const bs = await p.$$('#acts .btn');
  const t = (choiceIdx === undefined) ? bs[bs.length - 1] : bs[choiceIdx];
  await t.click();
  await sleep(250);
}

async function playToSettle(p, route) {
  await advance(p, route[0] === 'A' ? 0 : 1); // b1
  await advance(p); // fb1
  await advance(p); // b1x 刘顺出场
  await advance(p); // b2 回执
  await advance(p, route[1] === 'A' ? 0 : 1); // b3
  await advance(p); // fb3
  await advance(p); // b4
  await advance(p); // b5
  await advance(p, route[2] === 'A' ? 0 : 1); // b6
  await advance(p); // fb6
  await advance(p); // b7
  await advance(p); // b8 名场面
  await advance(p); // b9 -> settle
  await sleep(900); // 结算动画
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* ---- 1) 八路径全断言 ---- */
  for (const route of Object.keys(EXPECT)) {
    const { p, ctx } = await newGame(b);
    const exp = EXPECT[route];
    await playToSettle(p, route);

    const st = await p.evaluate(() => window.otDebug());
    assert(st.cash === exp.cash, `${route} 终局现金 ${st.cash} ≠ ${exp.cash}`);
    assert(st.helpers === (route[2] === 'A' ? 3 : 2), `${route} 人手 ${st.helpers} ≠ ${route[2] === 'A' ? 3 : 2}`);
    assert(st.flags.coolerPaid === (route[0] === 'A' ? 1 : 0), `${route} coolerPaid 错`);
    assert(st.flags.debtPromise === (route[0] === 'B' ? 1 : 0), `${route} debtPromise 错`);
    assert(st.flags.menuSign === (route[1] === 'B' ? 1 : 0), `${route} menuSign 错`);
    assert(st.flags.backpay === (route[2] === 'A' ? 1 : 0), `${route} backpay 错`);
    assert(st.flags.refund === (route[2] === 'B' ? 1 : 0), `${route} refund 错`);

    const ledgerSum = st.ledger.reduce((s, l) => s + l.a, 0);
    assert(ledgerSum === st.cash, `${route} 账本合计 ${ledgerSum} ≠ 现金 ${st.cash}`);
    assert(st.ledger.length === 6, `${route} 账本条目 ${st.ledger.length} ≠ 6`);

    const endTitle = await p.$eval('.endv .et', el => el.textContent);
    assert(endTitle === (route[2] === 'B' ? '出了岔子，钱退了' : '十二桌，吃干净了'), `${route} 结局标题 "${endTitle}" 错`);

    const tier = await p.$$eval('.sblock .bv', els => els.map(e => e.textContent));
    assert(tier[0] === exp.tier, `${route} 口碑档 "${tier[0]}" ≠ ${exp.tier}`);
    assert(tier[1] === (route[2] === 'A' ? '3 人' : '2 人'), `${route} 结算人手 "${tier[1]}" 错`);

    const totalRow = await p.$eval('.lrow.total .a', el => el.textContent);
    assert(totalRow.includes(st.cash.toLocaleString('zh-CN')), `${route} 期末行 "${totalRow}" 不含 ${st.cash}`);

    const hudStaff = await p.$eval('#hStaff', el => el.textContent);
    assert(hudStaff === String(route[2] === 'A' ? 3 : 2), `${route} HUD人手 "${hudStaff}" 错`);

    /* 钩子行 */
    await advance(p); // settle -> b10
    await sleep(500);
    const hook = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(hook.includes('六十份'), `${route} 钩子缺盒饭订单`);
    assert(hook.includes('预付 0'), `${route} 钩子缺四冲突(预付0)`);
    assert(hook.includes('第一夜 · 完'), `${route} 缺章末标记`);
    if (route[2] === 'A') assert(hook.includes('按批出'), `${route} 缺领班路见证行`);
    else assert(hook.includes('当桌说清'), `${route} 缺退款路见证行`);
    if (route[0] === 'A') assert(hook.includes('冷柜的灯'), `${route} 缺冷柜灯回声`);
    else assert(hook.includes('封条'), `${route} 缺封条回声`);

    /* ---- 2) 重开确认卡（只测两条路径） ---- */
    if (route === 'AAA' || route === 'BBB') {
      await advance(p); // 点 再来一晚
      await sleep(300);
      const cfShown = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display === 'flex');
      assert(cfShown, `${route} 重开确认卡未弹出`);
      await p.click('#cfNo');
      await sleep(250);
      const cfHidden = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display === 'none');
      assert(cfHidden, `${route} 取消未关闭确认卡`);
      await advance(p);
      await sleep(250);
      await p.click('#cfYes');
      await sleep(400);
      const coverBack = await p.evaluate(() => {
        const c = document.getElementById('cover');
        return getComputedStyle(c).display !== 'none' && !!document.getElementById('cvStart') && !document.getElementById('cvResume');
      });
      assert(coverBack, `${route} 重开后封面异常（应回到新开局）`);
    }
    console.log(`path ${route}: cash=${st.cash} end=${endTitle} tier=${tier[0]} OK`);
    await ctx.close();
  }

  /* ---- 3) HUD 现金即时反馈（A 路径付 800 后） ---- */
  {
    const { p, ctx } = await newGame(b);
    await advance(p, 0); // 付 800
    await sleep(300);
    const hud = await p.$eval('#hCash', el => el.textContent);
    assert(hud === '2,200', `HUD 现金 "${hud}" ≠ 2,200`);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 'b1fa', `节点 ${st.node} ≠ b1fa`);
    await ctx.close();
  }

  /* ---- 4) 存档恢复：玩到 b5，刷新，继续这一晚 ---- */
  {
    const { p, ctx } = await newGame(b);
    await advance(p, 0); // b1 A
    await advance(p); // fb
    await advance(p); // b1x
    await advance(p); // b2
    await advance(p, 1); // b3 B
    await advance(p); // fb
    await advance(p); // b4 -> b5
    await p.reload({ waitUntil: 'load' });
    await sleep(600);
    const hasResume = !!(await p.$('#cvResume'));
    assert(hasResume, '刷新后封面没有"继续这一晚"');
    await p.click('#cvResume');
    await sleep(500);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 'b5', `恢复节点 ${st.node} ≠ b5`);
    assert(st.cash === 3000 - 800 - 400, `恢复现金 ${st.cash} ≠ 1800`);
    const txt = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(txt.includes('主菜糊了'), '恢复后画面不是 b5 内容');

    /* ---- 5) ?reset 清档 ---- */
    await p.goto(URL + '?reset=1', { waitUntil: 'load' });
    await sleep(600);
    const sv = await p.evaluate(() => localStorage.getItem('ot_save'));
    assert(sv === null, `?reset 后存档未清（${sv ? '仍有' : 'null'}）`);
    const noResume = !(await p.$('#cvResume'));
    assert(noResume, '?reset 后仍有继续按钮');
    await ctx.close();
  }

  await b.close();
  srv.close();

  console.log('---- pageerrors:', errors.length ? errors : '(none)');
  if (fails.length) {
    console.log('FAILED ' + fails.length + ' assertions:');
    fails.forEach(f => console.log('  ✗ ' + f));
    process.exit(1);
  }
  console.log('ALL_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
