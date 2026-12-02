// v0.10 实测：耐心条/重点桌/批次/投诉/失败结局弧/口碑扣减
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');
const srv = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
}).listen(8943);
const fails = [];
function assert(c, m) { if (!c) fails.push(m); }

async function newGame(b) {
  const ctx = await b.createBrowserContext();
  const p = await ctx.newPage();
  p.on('pageerror', e => fails.push(String(e)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:8943/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 8000 });
  await sleep(200);
  return { p, ctx };
}
async function advance(p, i) {
  await p.waitForFunction(() => {
    const bs = document.querySelectorAll('#acts .btn');
    return bs.length > 0 && [...bs].some(x => x.onclick);
  }, { timeout: 9000 });
  await sleep(100);
  await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === undefined || k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, i);
  await sleep(90);
}
async function waitGame(p) { await p.waitForFunction(() => !!window.__mg, { timeout: 8000 }); }
async function toG1(p) {
  await p.click('#cvStart'); await sleep(250);
  for (let i = 0; i < 6; i++) await advance(p);
  await advance(p, 0); await advance(p); await advance(p);
  await waitGame(p);
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });

  /* 1. g1 结构：重点桌标记 + 耐心条 + 批次 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    const m = await p.evaluate(() => ({
      key: document.querySelectorAll('.mt.key').length,
      pat: document.querySelectorAll('.mt-pat').length,
      dishes: document.querySelectorAll('.dish').length,
      hidden: [...document.querySelectorAll('.dish')].filter(c => c.style.display === 'none').length
    }));
    assert(m.key === 1, `重点桌 ${m.key} ≠ 1`);
    assert(m.pat === 3, `耐心条 ${m.pat} ≠ 3（三个目标桌）`);
    assert(m.dishes === 3, `菜盘 ${m.dishes} ≠ 3`);
    assert(m.hidden === 1, `批次隐藏 ${m.hidden} ≠ 1（3 盘拆 2 批）`);
    // 逐路线参数：C1A(付800) 风险桌 1/2 耐心 110，主桌 150
    const pats = await p.evaluate(() => window.__mg.patMax);
    assert(pats[1] === 110 && pats[2] === 110, `冷柜路风险桌耐心 ${pats[1]}/${pats[2]} ≠ 110`);
    assert(pats[6] === 150, `主桌耐心 ${pats[6]} ≠ 150`);
    // 耐心条在走：等 2 秒宽度应下降
    const w1 = await p.evaluate(() => document.querySelector('.mt-pat .mt-pfill').style.width || '100%');
    await sleep(2000);
    const w2 = await p.evaluate(() => document.querySelector('.mt-pat .mt-pfill').style.width);
    assert(parseFloat(w2) < parseFloat(w1) || (w1 === '100%' && parseFloat(w2) < 100), `耐心条未衰减 ${w1}->${w2}`);
    // 批次：真实拖拽把批次 1 上齐 → 批次 2 出现
    const dragTo = async (sel, table) => {
      const dish = await p.$(sel);
      const tgt = await p.$('.mt[data-t="' + table + '"]');
      const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
      await p.mouse.move(db.x + db.width / 2, db.y + db.height / 2);
      await p.mouse.down();
      await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2, { steps: 8 });
      await p.mouse.up();
      await sleep(250);
    };
    await dragTo('.dish[data-t="1"]', '1');
    await dragTo('.dish[data-t="6"]', '6');
    const b2 = await p.evaluate(() => {
      const c = [...document.querySelectorAll('.dish')].find(x => x.dataset.batch === '2');
      return c ? c.style.display !== 'none' && !!c.onclick || c.style.display !== 'none' : false;
    });
    assert(b2, '批次 1 上齐后批次 2 未出现');
    await dragTo('.dish[data-t="2"]', '2');
    await sleep(600);
    const done = await p.evaluate(() => window.otDebug().node);
    assert(done === 's05', `批次拖拽全通后节点 ${done} ≠ s05`);
    await ctx.close();
  }

  /* 1b. 普通桌耐心自然归零 → 即时投诉红框 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => { window.__mg.pats[1] = 3; });
    await sleep(800);
    const comp = await p.evaluate(() => ({
      n: (window.otDebug().complaints || []).length,
      mark: document.querySelectorAll('.mt[data-t="1"].compl').length
    }));
    assert(comp.n === 1, `自然投诉未记录 ${comp.n}`);
    assert(comp.mark === 1, `自然投诉红框未渲染 ${comp.mark}`);
    await ctx.close();
  }

  /* 1c. 重点桌耐心自然归零 → 直接 f1a */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => { window.__mg.pats[6] = 3; });
    await sleep(900);
    const st = await p.evaluate(() => window.otDebug().node);
    assert(st === 'f1a', `重点桌归零后节点 ${st} ≠ f1a`);
    await ctx.close();
  }

  /* 2. 失败 → f1a 结局弧 → f1d 数据卡 → 成就 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => { window.otComplaint(9); window.otFinishGame(false); });
    await sleep(900);
    let st = await p.evaluate(() => ({ node: S.node, fail: S.failStats }));
    assert(st.node === 'f1a', `失败落点 ${st.node} ≠ f1a`);
    assert(st.fail && st.fail.left === 3 && st.fail.comp === 1, `失败统计 ${JSON.stringify(st.fail)}`);
    // 起承转合 3 屏 → 数据卡
    await advance(p); await advance(p); await advance(p);
    await sleep(400);
    const card = await p.evaluate(() => ({
      node: S.node,
      txt: document.querySelector('.death') ? document.querySelector('.death').textContent : '',
      ach: localStorage.getItem('ot_ach') || ''
    }));
    assert(card.node === 'f1d', `数据卡节点 ${card.node} ≠ f1d`);
    assert(card.txt.includes('这一晚，没撑住'), '失败结局标题缺失');
    assert(card.txt.includes('投诉桌'), '失败结局数据缺失');
    assert(card.ach.includes('hold'), `成就 hold 未解锁: ${card.ach}`);
    // 回到上一个决定
    const btns = await p.$$('#acts .btn');
    let back = null;
    for (const bb of btns) { const t = await bb.evaluate(el => el.textContent); if (t.includes('回到上一个决定')) { back = bb; break; } }
    await back.click(); await sleep(500);
    st = await p.evaluate(() => window.otDebug());
    assert(st.node === 's03', `失败卡回退 ${st.node} ≠ s03`);
    await ctx.close();
  }

  /* 3. 投诉扣口碑 + 账本投诉行 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => window.otComplaint(2));
    await p.evaluate(() => window.otFinishGame(true));
    await sleep(400);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 5; i++) await advance(p);
    await advance(p, 1); // s18c 不接加单
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(400);
    for (let i = 0; i < 40; i++) {
      const node = await p.evaluate(() => window.otDebug().node);
      if (node === 'settle' || node === 'cover' || node === 'b10') break;
      const isQ = (node === 'q1' || node === 'q2' || node === 'q3');
      await p.evaluate(k => { const b = [...document.querySelectorAll('#acts .btn')]; if (b.length) (b[k] || b[b.length - 1]).click(); }, isQ ? 0 : 999);
      await sleep(140);
    }
    await sleep(700);
    const r = await p.evaluate(() => ({
      rep: window.otDebug().rep,
      hasRow: [...document.querySelectorAll('.lrow .t')].some(t => t.textContent.includes('号桌投诉')),
      tier: document.querySelector('.sblock .bv').textContent
    }));
    /* 路线 A(付800)A(补货)A(结薪)：v13.1 急送=口碑3，rep=3-1=2 → 街坊认你了 */
    assert(r.rep === 2, `投诉后口碑分 ${r.rep} ≠ 2（3−1）`);
    assert(r.hasRow, '账本缺投诉行');
    assert(r.tier === '街坊认你了', `口碑档 ${r.tier} 错`);
    await ctx.close();
  }

  /* 4. 跨轮继承：g1 投诉桌 → g2 耐心缩短 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => { window.__mg.pats[1] = 3; });
    await sleep(700);
    const g1comp = await p.evaluate(() => (window.otDebug().complaints || []).slice());
    assert(g1comp.indexOf(1) >= 0, `g1 未记录 1 号桌投诉: ${g1comp}`);
    await p.evaluate(() => window.otFinishGame(true));
    await sleep(400);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p);
    for (let i = 0; i < 5; i++) await advance(p);
    await advance(p, 1); // s18c 不接加单
    await waitGame(p);
    const m = await p.evaluate(() => {
      const g = window.__mg;
      return { pat1: g.patMax[1], base: g.def.pat.base };
    });
    assert(m.pat1 === m.base * 10 - 40, `继承未生效: 桌1耐心 ${m.pat1} ≠ ${m.base * 10 - 40}（base*10−40）`);
    await p.evaluate(() => window.otFinishGame(true));
    await sleep(300);
    await ctx.close();
  }

  /* 5. 路线参数矩阵：签字路宽 / 换菜路宽 */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 1); await advance(p); await advance(p); // C1B 签字
    await waitGame(p);
    const pa = await p.evaluate(() => window.__mg.patMax);
    assert(pa[1] === 140 && pa[2] === 140, `签字路耐心 ${pa[1]}/${pa[2]} ≠ 140`);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 1); await advance(p); // C2B 换菜
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 0); await advance(p); // C3A
    for (let i = 0; i < 5; i++) await advance(p);
    await advance(p, 1); // s18c 不接加单
    await waitGame(p);
    const pb = await p.evaluate(() => window.__mg.patMax);
    /* 结薪路 g2=g2a（四盘：1/6/10/12），换菜+结薪：base15 → 150 */
    assert(pb[1] === 130 && pb[10] === 130 && pb[6] === 140, `换菜+结薪路耐心 ${JSON.stringify(pb)} 错`);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    await ctx.close();
  }

  /* 6. f1d 从头再来出口 */
  {
    const { p, ctx } = await newGame(b);
    await toG1(p);
    await p.evaluate(() => window.otFinishGame(false));
    await sleep(900);
    await advance(p); await advance(p); await advance(p);
    await sleep(400);
    const btns = await p.$$('#acts .btn');
    let rb = null;
    for (const bb of btns) { const t = await bb.evaluate(el => el.textContent); if (t.includes('从头再来')) { rb = bb; break; } }
    assert(!!rb, 'f1d 缺从头再来按钮');
    await rb.click(); await sleep(500);
    const atCover = await p.evaluate(() => {
      const c = document.getElementById('cover');
      return getComputedStyle(c).display !== 'none' && !!document.getElementById('cvStart');
    });
    assert(atCover, 'f1d 从头再来未回封面');
    const sv = await p.evaluate(() => localStorage.getItem('ot_save'));
    assert(sv && JSON.parse(sv).node === 'cover', '从头再来后存档异常');
    const ach = await p.evaluate(() => localStorage.getItem('ot_ach'));
    assert(ach && ach.includes('hold'), '成就应保留');
    await ctx.close();
  }

  /* 7. dead1 双出口 + 数据齐全（从头再来在 v07 已测，这里补按钮存在性） */
  {
    const { p, ctx } = await newGame(b);
    await p.click('#cvStart'); await sleep(250);
    for (let i = 0; i < 6; i++) await advance(p);
    await advance(p, 0); await advance(p); await advance(p);
    await waitGame(p); await p.evaluate(() => window.otFinishGame(true)); await sleep(300);
    for (let i = 0; i < 4; i++) await advance(p);
    await advance(p, 2); // c -> 确认卡
    await sleep(300);
    await p.click('#dcYes');
    await sleep(400);
    await advance(p); await advance(p); await advance(p); // -> dead1
    await sleep(400);
    const info = await p.evaluate(() => {
      const acts = [...document.querySelectorAll('#acts .btn')].map(b => b.textContent);
      return { node: S.node, acts, txt: document.querySelector('.death') ? document.querySelector('.death').textContent : '' };
    });
    assert(info.node === 'dead1', `dead1 节点 ${info.node}`);
    assert(info.txt.includes('+6000') && info.txt.includes('0') && info.txt.includes('转让'), 'dead1 数据不齐');
    assert(info.acts.some(t => t.includes('从头再来')) && info.acts.some(t => t.includes('回到上一个决定')), `dead1 出口不全: ${info.acts}`);
    await ctx.close();
  }

  /* 8. 非 fast 模式整局计时（真实动画节奏） */
  {
    const ctx = await b.createBrowserContext();
    const p = await ctx.newPage();
    await p.setViewport({ width: 390, height: 844 });
    await p.goto('http://127.0.0.1:8943/', { waitUntil: 'load' });
    await p.waitForSelector('#cvStart'); await sleep(300);
    await p.click('#cvStart'); await sleep(300);
    const piOk0 = await p.$('#piOk');
    if (piOk0) { await piOk0.click(); await sleep(300); }
    const t0 = Date.now();
    const nadv = async (i) => {
      await p.waitForFunction(() => {
        const bs = document.querySelectorAll('#acts .btn');
        return bs.length > 0 && [...bs].some(x => x.onclick);
      }, { timeout: 12000 });
      await sleep(150);
      await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; (k === undefined || k === -1 ? bs[bs.length - 1] : bs[k]).click(); }, i);
      await sleep(120);
    };
    for (let i = 0; i < 6; i++) await nadv();
    await nadv(0); await nadv(); await nadv(); await nadv();
    await p.waitForFunction(() => !!window.__mg, { timeout: 8000 });
    await sleep(1500); // 模拟开局观察
    await p.evaluate(() => window.otFinishGame(true)); await sleep(500);
    for (let i = 0; i < 4; i++) await nadv();
    await nadv(0); await nadv();
    for (let i = 0; i < 4; i++) await nadv();
    await nadv(0); await nadv();
    for (let i = 0; i < 5; i++) await nadv();
    await nadv(1); // s18c 不接加单
    await p.waitForFunction(() => !!window.__mg, { timeout: 8000 });
    await sleep(1500);
    await p.evaluate(() => window.otFinishGame(true)); await sleep(500);
    for (let i = 0; i < 40; i++) {
      const node = await p.evaluate(() => window.otDebug().node);
      if (node === 'settle' || node === 'b10' || node === 'cover') break;
      const bs = await p.$$('#acts .btn');
      if (!bs.length) break;
      const isQ = (node === 'q1' || node === 'q2' || node === 'q3');
      await p.evaluate(k => { const b = [...document.querySelectorAll('#acts .btn')]; b[k].click(); }, isQ ? 0 : b.__ ? -1 : bs.length - 1);
      await sleep(140);
    }
    await sleep(800);
    const secs = Math.round((Date.now() - t0) / 1000);
    console.log('== 非fast整局程序化点击耗时: ' + secs + ' 秒（人类阅读会再慢 1.5-2.5 倍）');
    assert(secs > 20 && secs < 240, `整局耗时异常 ${secs}s`);
    await ctx.close();
  }

  await b.close(); srv.close();
  if (fails.length) { console.log('FAILED:'); fails.forEach(f => console.log(' ✗ ' + f)); process.exit(1); }
  console.log('V10_TESTS_PASS');
})().catch(e => { console.error('CRASH', e); process.exit(2); });
