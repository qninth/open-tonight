// open-tonight v0.3 全路径回归：8 条选择路径 + 存档恢复 + ?reset + 重开确认
// 真实点击驱动（?fast=1 加速动画延迟），断言从游戏症状推导
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));

const ROOT = path.join(__dirname, '..');
const PORT = 8930;
const URL = `http://127.0.0.1:${PORT}/?fast=1`;
const srv = http.createServer((req, res) => {
  try {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
  } catch (e) { res.writeHead(404); res.end(); }
}).listen(PORT);

const fails = [];
const errors = [];
function assert(cond, msg) { if (!cond) fails.push(msg); }

const EXPECT = {
  AAA: { cash: 10200, tier: '有回头客' },
  AAB: { cash: 10440, tier: '街坊记住了' },
  ABA: { cash: 10500, tier: '街坊认你了' },
  ABB: { cash: 10740, tier: '有回头客' },
  BAA: { cash: 10000, tier: '有回头客' },
  BAB: { cash: 10240, tier: '街坊记住了' },
  BBA: { cash: 10300, tier: '街坊认你了' },
  BBB: { cash: 10540, tier: '有回头客' },
};

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => errors.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto(URL, { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(200);
  await p.click('#cvStart');
  await sleep(300);
  return { p, ctx };
}

async function advance(p, choiceIdx) {
  await p.waitForFunction(() => {
    const bs = document.querySelectorAll('#acts .btn');
    return bs.length > 0 && [...bs].some(x => x.onclick);
  }, { timeout: 9000 });
  await sleep(120);
  const bs = await p.$$('#acts .btn');
  const t = (choiceIdx === undefined) ? bs[bs.length - 1] : bs[choiceIdx];
  await t.click();
  await sleep(100);
}

async function waitGame(p, t = 8000) {
  await p.waitForFunction(() => !!window.__mg, { timeout: t });
}

async function finishGame(p, ok) {
  await p.evaluate(o => window.otFinishGame(o), ok);
  await sleep(350);
}

async function playToSettle(p, route) {
  for (let i = 0; i < 6; i++) await advance(p);              // s00 s01 s02
  await advance(p, route[0] === 'A' ? 0 : 1);                 // s03 C1
  await advance(p);                                            // fb
  await advance(p);                                            // s04x 动机桥
  await waitGame(p); await finishGame(p, true);                // g1 凉菜
  for (let i = 0; i < 4; i++) await advance(p);               // s05-s08
  await advance(p, route[1] === 'A' ? 0 : 1);                 // s09 C2
  await advance(p);                                            // fb
  for (let i = 0; i < 4; i++) await advance(p);               // s10-s13
  await advance(p, route[2] === 'A' ? 0 : 1);                 // s14 C3
  await advance(p);                                            // fb
  for (let i = 0; i < 5; i++) await advance(p);               // s15-s18 + s18b
  await advance(p, 1); // s18c 不接加单
  await waitGame(p); await finishGame(p, true);                // g2 热菜
  for (let i = 0; i < 40; i++) {                              // s19..settle 动态推进
    const node = await p.evaluate(() => window.otDebug().node);
    if (node === 'settle') break;
    if (node === 'q1' || node === 'q2' || node === 'q3') await advance(p, 0);
    else await advance(p);
  }
  await sleep(700);
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  for (const route of Object.keys(EXPECT)) {
    const { p, ctx } = await newGame(b);
    const exp = EXPECT[route];
    await playToSettle(p, route);

    const st = await p.evaluate(() => window.otDebug());
    assert(st.cash === exp.cash, `${route} 终局现金 ${st.cash} ≠ ${exp.cash}`);
    assert(st.helpers === (route[2] === 'A' ? 3 : 2), `${route} 人手 ${st.helpers} 错`);
    assert(st.flags.coolerPaid === (route[0] === 'A' ? 1 : 0), `${route} coolerPaid 错`);
    assert(st.flags.debtPromise === (route[0] === 'B' ? 1 : 0), `${route} debtPromise 错`);
    assert(st.flags.menuSign === (route[1] === 'B' ? 1 : 0), `${route} menuSign 错`);
    assert(st.flags.backpay === (route[2] === 'A' ? 1 : 0), `${route} backpay 错`);
    assert(st.flags.refund === (route[2] === 'B' ? 1 : 0), `${route} refund 错`);

    const ledgerSum = st.ledger.reduce((s, l) => s + l.a, 0);
    assert(ledgerSum === st.cash, `${route} 账本合计 ${ledgerSum} ≠ 现金 ${st.cash}`);
    assert(st.ledger.length === 8, `${route} 账本条目 ${st.ledger.length} ≠ 8`);
    assert(st.entered && st.entered.s31 && st.entered.s32 && st.entered.s33, `${route} 场内结算未触发`);

    const endTitle = await p.$eval('.endv .et', el => el.textContent);
    assert(endTitle === (route[2] === 'A' ? '账清了，人回来了' : '十二桌作证'), `${route} 结局标题 "${endTitle}" 错`);

    const tier = await p.$$eval('.sblock .bv', els => els.map(e => e.textContent));
    assert(tier[0] === exp.tier, `${route} 口碑档 "${tier[0]}" ≠ ${exp.tier}`);
    assert(tier[1] === (route[2] === 'A' ? '3 人' : '2 人'), `${route} 结算人手 "${tier[1]}" 错`);

    const totalRow = await p.$eval('.lrow.total .a', el => el.textContent);
    assert(totalRow.includes(st.cash.toLocaleString('zh-CN')), `${route} 期末行 "${totalRow}" 不含 ${st.cash}`);

    const hudStaff = await p.$eval('#hStaff', el => el.textContent);
    assert(hudStaff === String(route[2] === 'A' ? 3 : 2), `${route} HUD人手 "${hudStaff}" 错`);

    /* 钩子 */
    await advance(p); // settle -> b10
    await sleep(300);
    const hook = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(hook.includes('120 份'), `${route} 钩子缺 120 份`);
    assert(hook.includes('许立春'), `${route} 钩子缺验收人`);
    assert(hook.includes('第一夜 · 完'), `${route} 缺章末标记`);
    if (route[2] === 'A') assert(hook.includes('桌号给我留一张'), `${route} 缺陈姐回声行`);
    else assert(hook.includes('从头坐到尾'), `${route} 缺末桌客人回声行`);

    /* 重开确认（测两条路径） */
    if (route === 'AAA' || route === 'BBB') {
      await advance(p); // 点 第二章按钮
      await sleep(250);
      const cfShown = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display === 'flex');
      assert(cfShown, `${route} 重开确认卡未弹出`);
      await p.click('#cfNo');
      await sleep(200);
      const cfHidden = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display === 'none');
      assert(cfHidden, `${route} 取消未关闭确认卡`);
      await advance(p);
      await sleep(200);
      await p.click('#cfYes');
      await sleep(400);
      const coverBack = await p.evaluate(() => {
        const c = document.getElementById('cover');
        return getComputedStyle(c).display !== 'none' && !!document.getElementById('cvStart') && !document.getElementById('cvResume');
      });
      assert(coverBack, `${route} 重开后封面异常`);
    }
    console.log(`path ${route}: cash=${st.cash} end=${endTitle} tier=${tier[0]} OK`);
    await ctx.close();
  }

  /* 拖动上菜：真实拖拽 + 成功流转 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0);   // C1 当面付钱
    await advance(p);      // fb
    await advance(p);      // s04x 动机桥
    await waitGame(p);
    const dish = await p.$('.dish:not(.done)');
    const dt = await dish.evaluate(el => el.dataset.t);
    const tgt = await p.$('.mt[data-t="' + dt + '"]');
    const db = await dish.boundingBox();
    const tb = await tgt.boundingBox();
    await p.mouse.move(db.x + db.width / 2, db.y + db.height / 2);
    await p.mouse.down();
    await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2, { steps: 8 });
    await p.mouse.up();
    await sleep(250);
    const served = await p.evaluate(() => window.__mg ? window.__mg.served : -1);
    assert(served === 1, `拖动上菜 served=${served} ≠ 1`);
    await finishGame(p, true);
    await sleep(300);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's05', `g1 通过后节点 ${st.node} ≠ s05`);
    await ctx.close();
  }

  /* 死局选项 + 回到上一个决定 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0);   // C1 付800
    await advance(p);      // fb
    await advance(p);      // s04x
    await waitGame(p); await finishGame(p, true);
    for (let i = 0; i < 4; i++) await advance(p); // s05-s08
    await advance(p, 2);   // s09 c 转席 -> 确认卡
    await sleep(300);
    await p.click('#dcYes');
    await sleep(400);
    await advance(p);      // d1a
    await advance(p);      // d1b
    await advance(p);      // d1c
    await sleep(400);
    const dead = await p.evaluate(() => ({
      txt: document.querySelector('.death') ? document.querySelector('.death').textContent : '',
      ach: localStorage.getItem('ot_ach') || ''
    }));
    assert(dead.txt.includes('转让'), `死局卡缺失: "${dead.txt.slice(0, 40)}"`);
    assert(dead.txt.includes('合作愉快'), `死局缺结局标题`);
    assert(dead.txt.includes('+6000'), `死局缺结局数据`);
    assert(dead.ach.includes('deal'), `成就「合作愉快」未解锁: ${dead.ach}`);
    const btns = await p.$$('#acts .btn');
    let backBtn = null;
    for (const b of btns) {
      const txt = await b.evaluate(el => el.textContent);
      if (txt.includes('回到上一个决定')) { backBtn = b; break; }
    }
    await backBtn.click();
    await sleep(400);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's09', `恢复节点 ${st.node} ≠ s09`);
    assert(st.cash === 2200, `恢复现金 ${st.cash} ≠ 2200`);
    assert(st.route === 'A', `路线记录 "${st.route}" ≠ "A"`);
    assert(st.flags.menuSign === 0 && st.flags.menuFull === 0, '检查点状态被污染');
    await ctx.close();
  }

  /* 剧情线：分支回溯重选 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0);   // C1 A
    await advance(p);      // fb
    await advance(p);      // s04x
    await waitGame(p); await finishGame(p, true); // g1
    await advance(p);      // s05
    await p.evaluate(() => { document.getElementById('hudMap').click(); });
    await sleep(300);
    const hasPanel = await p.evaluate(() => getComputedStyle(document.getElementById('map')).display === 'block' && document.getElementById('mapSheet').classList.contains('open'));
    assert(hasPanel, '剧情线面板未弹出');
    await p.evaluate(() => {
      const opts = [...document.querySelectorAll('#map .ott-chip')];
      const b = opts.find(o => o.dataset.node === 's03' && o.dataset.k === 'b');
      b.click();
    });
    await sleep(300);
    await p.click('#jYes');
    await sleep(400);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's03', `回溯后节点 ${st.node} ≠ s03`);
    assert(st.cash === 3000, `回溯后现金 ${st.cash} ≠ 3000`);
    assert((st.history || []).length === 1 && st.history[0].node === 's03', `历史回滚异常 len=${(st.history||[]).length}`);
    await advance(p, 1); // C1 重选 B 签字
    await sleep(300);
    const st2 = await p.evaluate(() => window.otDebug());
    assert(st2.route === 'B', `重选后路线 ${st2.route} ≠ B`);
    assert(st2.cash === 3000, `签字路现金 ${st2.cash} ≠ 3000`);
    await ctx.close();
  }

  /* HUD 现金即时反馈 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); // 当面付钱
    await sleep(300);
    const hud = await p.$eval('#hCash', el => el.textContent);
    assert(hud === '2,200', `HUD 现金 "${hud}" ≠ 2,200`);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's04a', `节点 ${st.node} ≠ s04a`);
    await ctx.close();
  }

  /* 存档恢复：玩到 s05，刷新，继续这一晚 */
  {
    const { p, ctx } = await newGame(b);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); // C1 A
    await advance(p);    // fb
    await advance(p);    // s04x -> g1
    await waitGame(p); await finishGame(p, true); // g1 -> s05
    await p.reload({ waitUntil: 'load' });
    await sleep(500);
    const hasResume = !!(await p.$('#cvResume'));
    assert(hasResume, '刷新后封面没有"继续这一晚"');
    await p.click('#cvResume');
    await sleep(400);
    const st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's05', `恢复节点 ${st.node} ≠ s05`);
    assert(st.cash === 2200, `恢复现金 ${st.cash} ≠ 2200`);
    const txt = await p.evaluate(() => document.querySelector('#stage .copy').textContent);
    assert(txt.includes('刘顺'), '恢复后画面不是 s05 内容');

    /* ?reset 清档 */
    await p.goto(`http://127.0.0.1:${PORT}/?reset=1`, { waitUntil: 'load' });
    await sleep(500);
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
