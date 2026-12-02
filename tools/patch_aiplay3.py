# -*- coding: utf-8 -*-
# ai_play.cjs v3 补丁：桌号规范化 / settle 结局判定 / 批次耐心 / 拖拽失败显式 / 3次重试
import re
path = r"C:\Users\15\work\open-tonight\tests\ai_play.cjs"
src = open(path, encoding="utf-8").read()
n = 0

def rep(old, new):
    global src, n
    if old not in src:
        print("!!MISS:", old[:70].replace("\n", " "))
        return
    src = src.replace(old, new, 1)
    n += 1

# 1) curlAsk 重试 2 -> 3 次
src = src.replace("if (n < 2) return setTimeout(() => attempt(n + 1), 4000);",
                  "if (n < 3) return setTimeout(() => attempt(n + 1), 6000);")
n += src.count("if (n < 3) return setTimeout(() => attempt(n + 1), 6000);")

# 2) snap 增加 _settled
rep("      node: dbg.node, cash: dbg.cash, rep: dbg.rep, staff: dbg.staff,\n      copy:",
    "      node: dbg.node, cash: dbg.cash, rep: dbg.rep, staff: dbg.staff, settled: !!dbg._settled,\n      copy:")

# 3) mgState：耐心只列当前待上桌的
rep("    const pats = {};\n    Object.keys(g.pats || {}).forEach(t => { pats[t] = Math.ceil((g.pats[t] || 0) / 10) + '秒'; });",
    "    const pats = {};\n    dishes.forEach(d => { if (g.pats && g.pats[d.t] !== undefined) pats[d.t] = Math.ceil(g.pats[d.t] / 10) + '秒'; });")

# 4) 桌号规范化 + 拖拽失败显式
rep("        const order = (ans.order && ans.order.length) ? ans.order.map(String) : cur.dishes.map(d => d.t);",
    "        const rawOrder = (ans.order && ans.order.length) ? ans.order : cur.dishes.map(d => d.t);\n        const order = rawOrder.map(x => String(x).replace(/[^0-9]/g, '')).filter(x => x.length);")
rep("        for (const t of order) { await dragAny('.dish[data-t=\"' + t + '\"]', t); }",
    "        for (const t of order) {\n          const ok = await dragAny('.dish[data-t=\"' + t + '\"]', t);\n          if (!ok) trace.push('  ⚠ 拖拽未命中：' + t + '号桌（菜盘不存在或不可见）');\n        }")

# 5) 结局判定：settle / _settled / 再来一晚
rep("    if (/^s2[0-9]/.test(s.node) || s.btns.some(t => t.includes('再来一晚'))) {",
    "    if (s.node === 'settle' || s.settled || s.btns.some(t => t.includes('再来一晚'))) {")
rep("      const final = await p.evaluate(() => {\n        const d = window.otDebug();\n        return { cash: d.cash, rep: d.rep, staff: d.staff, ach: JSON.parse(localStorage.getItem('ot_ach') || '[]') };\n      });",
    "      await sleep(2500);\n      const final = await p.evaluate(() => {\n        const d = window.otDebug();\n        const led = (d.log || []).filter(l => l.node === 'settle').map(l => l.lines && l.lines[0] && l.lines[0].t);\n        return { cash: d.cash, rep: d.rep, staff: d.staff, settleLine: led[led.length - 1] || '', ach: JSON.parse(localStorage.getItem('ot_ach') || '[]') };\n      });")
rep("      trace.push('**终态** 现金 ' + final.cash + ' · 口碑 ' + final.rep + ' · 人手 ' + final.staff + ' · 成就 ' + JSON.stringify(final.ach));",
    "      trace.push('**终态** 现金 ' + final.cash + ' · 口碑 ' + final.rep + ' · 人手 ' + final.staff + ' · 成就 ' + JSON.stringify(final.ach) + (final.settleLine ? '｜' + final.settleLine : ''));")

# 6) 提示词强调纯数字
rep("'\\n只回 JSON：{\"order\":[\"桌号\",...],\"reason\":\"一句话策略\"}', 200));",
    "'\\norder 只放纯数字桌号（\"1\"、\"6\"），不要带号桌字样。\\n只回 JSON：{\"order\":[\"1\",\"6\"],\"reason\":\"一句话策略\"}', 200));")

open(path, "w", encoding="utf-8").write(src)
print("PATCHED", n, "spots")
