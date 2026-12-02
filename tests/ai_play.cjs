// AI 真实试玩驱动：模型逐屏读状态、自己决策、真实点击/拖拽，玩完整局写试玩报告
// 用法：node tests/ai_play.cjs <model> <tag>   例：node tests/ai_play.cjs gemini-4-neon neon
const PUP = 'C:/Users/15/work/wave-promise/node_modules/puppeteer';
const puppeteer = require(PUP);
const http = require('http');
const fs = require('fs');
const path = require('path');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ROOT = path.join(__dirname, '..');

const MODEL = process.argv[2] || 'gemini-4-neon';
const TAG = process.argv[3] || MODEL;
const LINES = fs.readFileSync(path.join(__dirname, '_aiplay_key.txt'), 'utf8').trim().split('\n');
const provName = MODEL.startsWith('gpt') ? 'totokens-gpt' : 'totokens-all';
const prov = LINES.map(l => l.split(' ')).find(l => l[0] === provName);
const BASE = prov[1], KEY = prov[2];

const srv = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(ROOT, 'index.html')));
}).listen(8941 + (TAG.length % 50));
const PORT = 8941 + (TAG.length % 50);

let apiFails = 0;
function curlAsk(userText, maxTokens) {
  return new Promise(resolve => {
    const payload = JSON.stringify({
      model: MODEL,
      messages: [{ role: 'user', content: userText }],
      max_tokens: maxTokens || 400
    });
    const tmp = path.join(require('os').tmpdir(), 'aip_' + TAG + '_' + Date.now() + '.json').replace(/\\/g, '/');
    fs.writeFileSync(tmp, payload);
    const { execFile } = require('child_process');
    const attempt = n => execFile('curl', ['-s', '--ssl-no-revoke', '-m', '120',
      '-H', 'Authorization: Bearer ' + KEY,
      '-H', 'Content-Type: application/json',
      '-d', '@' + tmp,
      BASE.replace(/\/$/, '') + '/chat/completions'],
      { timeout: 130000, maxBuffer: 8 * 1024 * 1024 },
      (err, stdout) => {
        if (err || !stdout) {
          console.error('  [curl fail #' + n + ']', String(err || 'empty').slice(0, 150));
          if (n < 3) return setTimeout(() => attempt(n + 1), 6000);
          apiFails++;
          fs.unlink(tmp, () => {});
          return resolve(null);
        }
        fs.unlink(tmp, () => {});
        try {
          const j = JSON.parse(stdout);
          const c = j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content;
          if (c) return resolve(c);
          console.error('  [api bad]', stdout.slice(0, 150));
          if (n < 3) return setTimeout(() => attempt(n + 1), 6000);
          apiFails++;
        } catch (e) {
          console.error('  [api parse]', String(e).slice(0, 100));
          if (n < 3) return setTimeout(() => attempt(n + 1), 6000);
          apiFails++;
        }
        resolve(null);
      });
    attempt(1);
  });
}

function extractJson(txt) {
  if (!txt) return null;
  const m = txt.match(/\{[\s\S]*\}/);
  if (!m) return null;
  try { return JSON.parse(m[0]); } catch (e) {
    try { return JSON.parse(m[0].replace(/,\s*}/g, '}')); } catch (e2) { return null; }
  }
}

(async () => {
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  p.on('pageerror', e => console.error('  [pageerror]', String(e).slice(0, 150)));
  await p.setViewport({ width: 390, height: 844 });
  await p.goto('http://127.0.0.1:' + PORT + '/?fast=1', { waitUntil: 'load' });
  await p.waitForSelector('#cvStart', { timeout: 9000 });
  await sleep(400);

  const trace = [];
  let over = false, deaths = 0, abortReason = null;

  const snap = () => p.evaluate(() => {
    const dbg = window.otDebug();
    const copy = document.querySelector('#stage .copy');
    const bs = [...document.querySelectorAll('#acts .btn')].map((x, i) => (i + 1) + '. ' + x.textContent.trim());
    const cf = getComputedStyle(document.getElementById('confirm')).display !== 'none';
    return {
      node: dbg.node, cash: dbg.cash, rep: dbg.rep, staff: dbg.helpers, settled: !!dbg._settled,
      copy: copy ? copy.innerText.replace(/\n+/g, ' / ').slice(0, 460) : '',
      btns: bs, confirm: cf,
      ledger: (dbg.ledger || []).slice(-4).map(l => (l.t || '') + ' ' + (l.a > 0 ? '+' : '') + l.a + ' 元')
    };
  });

  const mgState = () => p.evaluate(() => {
    const g = window.__mg;
    if (!g) return null;
    const dishes = [...document.querySelectorAll('.dish')].filter(d => d.style.display !== 'none' && !d.classList.contains('done'))
      .map(d => ({ t: d.dataset.t, name: d.textContent.trim().slice(0, 14) }));
    const pats = {};
    dishes.forEach(d => { if (g.pats && g.pats[d.t] !== undefined) pats[d.t] = Math.ceil(g.pats[d.t] / 10) + '秒'; });
    const urges = [...document.querySelectorAll('.mt.urge')].map(m => m.dataset.t);
    const pb = document.getElementById('mgPromise');
    const promise = pb && getComputedStyle(pb).display !== 'none' ? pb.textContent : '';
    const promTables = [...document.querySelectorAll('.mt.promise')].map(m => m.dataset.t);
    return { title: document.querySelector('.mg-title') ? document.querySelector('.mg-title').textContent : '', dishes, pats, urges, promise, promTables };
  });
  const hold = v => p.evaluate(x => { window.__mgHold = x; }, v);

  const dragAny = async (sel, table) => {
    const dish = await p.$(sel);
    if (!dish) return false;
    const tgt = await p.$('.mt[data-t="' + table + '"]');
    if (!tgt) return false;
    const db = await dish.boundingBox(); const tb = await tgt.boundingBox();
    if (!db || !tb) return false;
    await p.mouse.move(db.x + db.width / 2, db.y + db.height / 2);
    await p.mouse.down();
    await p.mouse.move(tb.x + tb.width / 2, tb.y + tb.height / 2, { steps: 8 });
    await p.mouse.up();
    await sleep(280);
    return true;
  };

  /* 开场 */
  await p.click('#cvStart'); await sleep(300);
  trace.push('# 开局');

  let step = 0;
  const t0 = Date.now();
  while (!over && step < 150) {
    step++;
    if (apiFails >= 4) { abortReason = 'API连续失败4次，试玩中止（通道问题非游戏问题）'; break; }
    /* 1) 转席确认卡 */
    const cfShown = await p.evaluate(() => getComputedStyle(document.getElementById('confirm')).display !== 'none');
    if (cfShown) {
      const cfTxt = await p.evaluate(() => document.getElementById('confirm').innerText.replace(/\n+/g, ' / ').slice(0, 200));
      const cfBtns = await p.evaluate(() => [...document.querySelectorAll('#confirm .btn, #confirm button')].map((x, i) => (i + 1) + '. ' + x.textContent.trim()));
      const ans = extractJson(await curlAsk('你在玩县城饭店经营游戏。弹出确认卡：' + cfTxt + '\n选项：' + (cfBtns.join('　') || '1) 确认 2) 取消') + '\n只回 JSON：{"choice":<序号>,"reason":"一句话"}', 200));
      if (!ans) { abortReason = '确认卡决策API失败'; break; }
      const idx = Math.max(1, Math.min(cfBtns.length || 2, parseInt(ans.choice) || 1));
      trace.push('**确认卡** ' + cfTxt.slice(0, 50) + ' → ' + (cfBtns[idx - 1] || idx) + '（' + (ans.reason || '') + '）');
      await p.evaluate(k => { const bs = [...document.querySelectorAll('#confirm .btn, #confirm button')]; (bs[k - 1] || bs[0]).click(); }, idx);
      await sleep(500);
      continue;
    }
    /* 2) 小游戏（AI 思考时冻结倒计时） */
    const mg = await mgState();
    if (mg && mg.dishes.length) {
      await hold(true);
      let batchNo = 1;
      while (batchNo <= 4) {
        const cur = await mgState();
        if (!cur || !cur.dishes.length) break;
        const dishLines = cur.dishes.map(d => d.t + '号桌←' + d.name).join('；');
        const patLines = Object.keys(cur.pats).map(t => t + '号桌剩' + cur.pats[t]).join('，');
        const ans = extractJson(await curlAsk(
          '上菜小游戏（把菜盘拖到对应桌号）。每桌有耐心倒计时（10秒=1格），耐心归零=投诉扣口碑；红条桌=快掀桌（重点桌归零=直接失败）。刚上菜的盘会自动收走。\n' +
          (cur.promise ? '本局承诺：' + cur.promise + '（带“诺”角标的桌：' + (cur.promTables || []).join(',') + '）\n' : '') +
          '当前待上：' + dishLines +
          '\n各桌耐心：' + (patLines || '未显示') + (cur.urges && cur.urges.length ? '\n⚠催菜桌：' + cur.urges.join(',') : '') +
          '\norder 只放纯数字桌号（"1"、"6"），不要带号桌字样。\n只回 JSON：{"order":["1","6"],"reason":"一句话策略"}', 200));
        if (!ans) { abortReason = '上菜决策API失败'; break; }
        const rawOrder = (ans.order && ans.order.length) ? ans.order : cur.dishes.map(d => d.t);
        const order = rawOrder.map(x => String(x).replace(/[^0-9]/g, '')).filter(x => x.length);
        trace.push('**上菜·批' + batchNo + '** ' + dishLines.slice(0, 70) + '｜耐心:' + (patLines || '-').slice(0, 50) + ' → ' + order.join('>') + '（' + (ans.reason || '') + '）');
        await hold(false);
        for (const t of order) {
          const ok = await dragAny('.dish[data-t="' + t + '"]', t);
          if (!ok) trace.push('  ⚠ 拖拽未命中：' + t + '号桌（菜盘不存在或不可见）');
        }
        await hold(true);
        batchNo++;
        await sleep(400);
      }
      await hold(false);
      if (abortReason) break;
      await p.waitForFunction(() => !window.__mg, { timeout: 90000 }).catch(() => {});
      await sleep(600);
      const st = await p.evaluate(() => window.otDebug().node);
      if (/^f/.test(st)) {
        deaths++;
        trace.push('**上菜失败弧** node=' + st + '（第' + deaths + '次死亡）');
        if (deaths >= 2) {
          trace.push('**终态** 上菜连续失败2次，判定本局失败结局');
          over = true;
        }
      }
      continue;
    }
    /* 3) 剧情推进 */
    await p.waitForFunction(() => {
      const bs = document.querySelectorAll('#acts .btn');
      return bs.length > 0 && [...bs].some(x => x.onclick);
    }, { timeout: 9000 }).catch(() => {});
    await sleep(320);
    let s = await snap();
    if (!s.btns.length) {
      await sleep(1500);
      s = await snap();
      if (!s.btns.length) { over = true; trace.push('**结束** node=' + s.node + '（无按钮）'); break; }
    }
    if (s.node === 'settle' || s.settled || s.btns.some(t => t.includes('再来一晚'))) {
      trace.push('**结局** node=' + s.node + ' ' + s.copy.slice(0, 80));
      await sleep(2500);
      const final = await p.evaluate(() => {
        const d = window.otDebug();
        const led = (d.log || []).filter(l => l.node === 'settle').map(l => l.lines && l.lines[0] && l.lines[0].t);
        const rows = (d.ledger || []).slice(-10).map(l => (l.t || '') + ' ' + (l.a > 0 ? '+' : '') + l.a + ' 元');
        return { cash: d.cash, rep: d.rep, staff: d.helpers, settleLine: led[led.length - 1] || '', ledgerRows: rows, ach: JSON.parse(localStorage.getItem('ot_ach') || '[]') };
      });
      trace.push('**终态** 现金 ' + final.cash + ' · 口碑 ' + final.rep + ' · 人手 ' + final.staff + ' · 成就 ' + JSON.stringify(final.ach) + (final.settleLine ? '｜' + final.settleLine : ''));
      if (final.ledgerRows && final.ledgerRows.length) trace.push('**结算页逐笔** ' + final.ledgerRows.join(' | '));
      const duelRow = await p.evaluate(() => { const d = document.querySelector('.duelrow'); return d ? d.textContent.trim() : ''; });
      if (duelRow) trace.push('**结算页对峙** ' + duelRow);
      const prows = await p.evaluate(() => [...document.querySelectorAll('.prow')].map(e => e.textContent.trim()));
      if (prows.length) trace.push('**结算页承诺** ' + prows.join(' | '));
      over = true;
      break;
    }
    if (s.btns.length === 1) {
      trace.push('- ' + s.node + ' ' + s.copy.slice(0, 200) + (s.btns[0].match(/^[0-9]+\. (.+)/) || [, ''])[1]);
      await p.evaluate(() => { const bs = [...document.querySelectorAll('#acts .btn')]; bs[bs.length - 1].click(); });
      await sleep(150);
    } else {
      const ans = extractJson(await curlAsk(
        '你在玩《这家店今晚不关门》（县城老饭店翻盘，竖屏叙事+轻经营）。当前屏剧情：' + s.copy +
        '\n状态：现金' + s.cash + ' 口碑' + s.rep + ' 人手' + s.staff +
        '\n选项：' + s.btns.join('　') +
        '\n只回 JSON：{"choice":<选项序号>,"reason":"一句话理由"}', 250));
      if (!ans) { abortReason = '剧情决策API失败'; break; }
      const idx = Math.max(1, Math.min(s.btns.length, parseInt(ans.choice) || 1));
      trace.push('**决定** ' + s.node + ' ' + s.copy.slice(0, 120) + ' → 选[' + s.btns[idx - 1] + ']（' + ((ans && ans.reason) || '-') + '）');
      await p.evaluate((k) => { const bs = [...document.querySelectorAll('#acts .btn')]; bs[k - 1].click(); }, idx);
      await sleep(250);
    }
  }
  const secs = Math.round((Date.now() - t0) / 1000);
  trace.push('\n（AI 试玩全程 ' + secs + ' 秒，' + step + ' 步，死亡 ' + deaths + ' 次' + (abortReason ? '，中止原因：' + abortReason : '') + '）');

  /* 试玩报告 */
  const report = await curlAsk(
    '你刚刚以玩家身份通关了《这家店今晚不关门》（县城老饭店翻盘叙事游戏）。下面是你的完整游玩轨迹：\n' +
    trace.join('\n').slice(0, 6000) +
    '\n\n请写一份诚实的试玩报告（中文，直接输出正文）：\n' +
    '1) 第一屏钩子有没有抓住你（收到三十年前收条那一刻）\n2) 每个决定你当时的真实权衡\n3) 爽点峰值在哪、最不爽/最看不懂在哪\n4) 上菜环节的压力与节奏评价\n5) 结算页是否让你看懂"我为什么赢"\n6) 你会不会想再玩一遍换个选择，为什么\n7) 评分 1-10\n末行：VERDICT: PASS（可发版）或 VERDICT: FAIL（列出必改项）',
    1200);
  fs.writeFileSync(path.join(__dirname, 'aip_' + TAG + '.md'),
    '# AI 试玩报告（' + MODEL + '）\n\n## 轨迹\n' + trace.join('\n') + '\n\n## 报告\n' + (report || '(api失败)') + '\n');
  console.log('AIPLAY_DONE ' + TAG + ' (' + secs + 's, ' + step + ' steps, deaths=' + deaths + (abortReason ? ', ABORT=' + abortReason : '') + ')');
  await b.close(); srv.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
