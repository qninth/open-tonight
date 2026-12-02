# -*- coding: utf-8 -*-
# ai_play.cjs v2: curl 通道 + __mgHold + 耐心提示 + 失败弧计数 + API 失败中止
path = r"C:\Users\15\work\open-tonight\tests\ai_play.cjs"
src = open(path, encoding="utf-8").read()

def rep(old, new):
    global src
    assert old in src, "MISS:" + old[:60]
    src = src.replace(old, new, 1)

# 1) ask() -> curl
old_ask = src[src.index("async function ask(userText, maxTokens) {"):src.index("function extractJson")]
new_ask = (
"let apiFails = 0;\n"
"function curlAsk(userText, maxTokens) {\n"
"  return new Promise(resolve => {\n"
"    const payload = JSON.stringify({\n"
"      model: MODEL,\n"
"      messages: [{ role: 'user', content: userText }],\n"
"      max_tokens: maxTokens || 400\n"
"    });\n"
"    const tmp = path.join(require('os').tmpdir(), 'aip_' + TAG + '_' + Date.now() + '.json');\n"
"    fs.writeFileSync(tmp, payload);\n"
"    const { execFile } = require('child_process');\n"
"    execFile('curl', ['-s', '--ssl-no-revoke', '-m', '120',\n"
"      '-H', 'Authorization: Bearer ' + KEY,\n"
"      '-H', 'Content-Type: application/json',\n"
"      '-d', '@' + tmp,\n"
"      BASE.replace(/\\/$/, '') + '/chat/completions'],\n"
"      { timeout: 130000, maxBuffer: 8 * 1024 * 1024 },\n"
"      (err, stdout) => {\n"
"        fs.unlink(tmp, () => {});\n"
"        if (err) { apiFails++; return resolve(null); }\n"
"        try {\n"
"          const j = JSON.parse(stdout);\n"
"          const c = j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content;\n"
"          if (c) return resolve(c);\n"
"          apiFails++;\n"
"        } catch (e) { apiFails++; }\n"
"        resolve(null);\n"
"      });\n"
"  });\n"
"}\n"
"\n"
)
src = src.replace(old_ask, new_ask, 1)
src = src.replace("await ask(", "await curlAsk(")

# 2) 状态变量
rep("  const trace = [];\n  let over = false;",
    "  const trace = [];\n  let over = false, deaths = 0, abortReason = null;")

# 3) 端口变量
rep("}).listen(8941 + (TAG.length % 50));",
    "const PORT = 8941 + (TAG.length % 50);\n}).listen(PORT);")
rep("await p.goto('http://127.0.0.1:' + (8941 + (TAG.length % 50)) + '/?fast=1'",
    "await p.goto('http://127.0.0.1:' + PORT + '/?fast=1'")

# 4) mgState 耐心/催菜 + hold
old_mg = src[src.index("  const mgState = () => p.evaluate(() => {"):src.index("  const dragAny = async (sel, table) => {")]
new_mg = (
"  const mgState = () => p.evaluate(() => {\n"
"    const g = window.__mg;\n"
"    if (!g) return null;\n"
"    const dishes = [...document.querySelectorAll('.dish')].filter(d => d.style.display !== 'none' && !d.classList.contains('done'))\n"
"      .map(d => ({ t: d.dataset.t, name: d.textContent.trim().slice(0, 14) }));\n"
"    const pats = {};\n"
"    Object.keys(g.pats || {}).forEach(t => { pats[t] = Math.ceil((g.pats[t] || 0) / 10) + '秒'; });\n"
"    const urges = [...document.querySelectorAll('.mt.urge')].map(m => m.dataset.t);\n"
"    return { title: document.querySelector('.mg-title') ? document.querySelector('.mg-title').textContent : '', dishes, pats, urges };\n"
"  });\n"
"  const hold = v => p.evaluate(x => { window.__mgHold = x; }, v);\n"
"\n"
)
src = src.replace(old_mg, new_mg, 1)

# 5) 主循环头部
rep("  while (!over && step < 130) {\n    step++;\n    /* 1) 转席确认卡 */",
    "  while (!over && step < 150) {\n    step++;\n    if (apiFails >= 4) { abortReason = 'API连续失败4次，试玩中止（通道问题非游戏问题）'; break; }\n    /* 1) 转席确认卡 */")

# 6) 确认卡块
old_cf = src[src.index("    if (cfShown) {"):src.index("    /* 2) 小游戏 */")]
new_cf = (
"    if (cfShown) {\n"
"      const cfTxt = await p.evaluate(() => document.getElementById('confirm').innerText.replace(/\\n+/g, ' / ').slice(0, 200));\n"
"      const cfBtns = await p.evaluate(() => [...document.querySelectorAll('#confirm .btn, #confirm button')].map((x, i) => (i + 1) + '. ' + x.textContent.trim()));\n"
"      const ans = extractJson(await curlAsk('你在玩县城饭店经营游戏。弹出确认卡：' + cfTxt + '\\n选项：' + (cfBtns.join('　') || '1) 确认 2) 取消') + '\\n只回 JSON：{\"choice\":<序号>,\"reason\":\"一句话\"}', 200));\n"
"      if (!ans) { abortReason = '确认卡决策API失败'; break; }\n"
"      const idx = Math.max(1, Math.min(cfBtns.length || 2, parseInt(ans.choice) || 1));\n"
"      trace.push('**确认卡** ' + cfTxt.slice(0, 50) + ' → ' + (cfBtns[idx - 1] || idx) + '（' + (ans.reason || '') + '）');\n"
"      await p.evaluate(k => { const bs = [...document.querySelectorAll('#confirm .btn, #confirm button')]; (bs[k - 1] || bs[0]).click(); }, idx);\n"
"      await sleep(500);\n"
"      continue;\n"
"    }\n"
)
src = src.replace(old_cf, new_cf, 1)

# 7) 小游戏块
old_mgblock = src[src.index("    /* 2) 小游戏 */"):src.index("    /* 3) 剧情推进 */")]
new_mgblock = (
"    /* 2) 小游戏（AI 思考时冻结倒计时） */\n"
"    const mg = await mgState();\n"
"    if (mg && mg.dishes.length) {\n"
"      await hold(true);\n"
"      let batchNo = 1;\n"
"      while (batchNo <= 4) {\n"
"        const cur = await mgState();\n"
"        if (!cur || !cur.dishes.length) break;\n"
"        const dishLines = cur.dishes.map(d => d.t + '号桌←' + d.name).join('；');\n"
"        const patLines = Object.keys(cur.pats).map(t => t + '号桌剩' + cur.pats[t]).join('，');\n"
"        const ans = extractJson(await curlAsk(\n"
"          '上菜小游戏（把菜盘拖到对应桌号）。每桌有耐心倒计时（10秒=1格），耐心归零=投诉扣口碑；红条桌=快掀桌（重点桌归零=直接失败）。刚上菜的盘会自动收走。\\n当前待上：' + dishLines +\n"
"          '\\n各桌耐心：' + (patLines || '未显示') + (cur.urges && cur.urges.length ? '\\n⚠催菜桌：' + cur.urges.join(',') : '') +\n"
"          '\\n只回 JSON：{\"order\":[\"桌号\",...],\"reason\":\"一句话策略\"}', 200));\n"
"        if (!ans) { abortReason = '上菜决策API失败'; break; }\n"
"        const order = (ans.order && ans.order.length) ? ans.order.map(String) : cur.dishes.map(d => d.t);\n"
"        trace.push('**上菜·批' + batchNo + '** ' + dishLines.slice(0, 70) + '｜耐心:' + (patLines || '-').slice(0, 50) + ' → ' + order.join('>') + '（' + (ans.reason || '') + '）');\n"
"        await hold(false);\n"
"        for (const t of order) { await dragAny('.dish[data-t=\"' + t + '\"]', t); }\n"
"        await hold(true);\n"
"        batchNo++;\n"
"        await sleep(400);\n"
"      }\n"
"      await hold(false);\n"
"      if (abortReason) break;\n"
"      await p.waitForFunction(() => !window.__mg, { timeout: 90000 }).catch(() => {});\n"
"      await sleep(600);\n"
"      const st = await p.evaluate(() => window.otDebug().node);\n"
"      if (/^f/.test(st)) {\n"
"        deaths++;\n"
"        trace.push('**上菜失败弧** node=' + st + '（第' + deaths + '次死亡）');\n"
"        if (deaths >= 2) {\n"
"          trace.push('**终态** 上菜连续失败2次，判定本局失败结局');\n"
"          over = true;\n"
"        }\n"
"      }\n"
"      continue;\n"
"    }\n"
)
src = src.replace(old_mgblock, new_mgblock, 1)

# 8) 剧情推进
rep(
"    const s = await snap();\n"
"    if (!s.btns.length) { over = true; break; }\n"
"    const endBtn = s.btns.find(t => t.includes('再来一晚') || t.includes('重开'));\n"
"    if (endBtn || (s.node && /^s2[0-9]/.test(s.node))) {",
"    let s = await snap();\n"
"    if (!s.btns.length) {\n"
"      await sleep(1500);\n"
"      s = await snap();\n"
"      if (!s.btns.length) { over = true; trace.push('**结束** node=' + s.node + '（无按钮）'); break; }\n"
"    }\n"
"    if (/^s2[0-9]/.test(s.node) || s.btns.some(t => t.includes('再来一晚'))) {"
)
rep(
"      let idx = ans && ans.choice ? Math.max(1, Math.min(s.btns.length, parseInt(ans.choice))) : 1;",
"      if (!ans) { abortReason = '剧情决策API失败'; break; }\n"
"      const idx = Math.max(1, Math.min(s.btns.length, parseInt(ans.choice) || 1));"
)

# 9) 收尾
rep("  trace.push('\\n（AI 试玩全程 ' + secs + ' 秒，' + step + ' 步）');",
    "  trace.push('\\n（AI 试玩全程 ' + secs + ' 秒，' + step + ' 步，死亡 ' + deaths + ' 次' + (abortReason ? '，中止原因：' + abortReason : '') + '）');")
rep("  console.log('AIPLAY_DONE ' + TAG + ' (' + secs + 's, ' + step + ' steps)');",
    "  console.log('AIPLAY_DONE ' + TAG + ' (' + secs + 's, ' + step + ' steps, deaths=' + deaths + (abortReason ? ', ABORT=' + abortReason : '') + ')');")

open(path, "w", encoding="utf-8").write(src)
print("AI PLAY DRIVER v2 WRITTEN")
