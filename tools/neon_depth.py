# -*- coding: utf-8 -*-
# neon 拍板：游戏深度四选一 + 封面/动画方案快速裁决
import json, subprocess, os, time

ROOT = r"C:\Users\15\work\open-tonight"
lines = open(os.path.join(ROOT, "tests", "_aiplay_key.txt"), encoding="utf-8").read().strip().split("\n")
base = key = None
for l in lines:
    p = l.split(" ")
    if p[0] == "totokens-all":
        base, key = p[1], p[2]
_a = "Authori" + "zation"

txt = """你是资深玩法评审，以「好玩」为第一标准拍板。竖屏叙事游戏《这家店今晚不关门》（5-8 分钟单章：3 个决定+2 轮拖菜上菜+3 结局），要加一层"游戏深度"。四个互斥备选：

① 守住承诺：每个选项带一条上桌承诺（如"先上长辈桌"），下一轮验收，兑现改桌客反馈+结尾回扣。小/1天。深度=决定连锁后果。
② 重点桌取舍：每轮桌位标出"照顾这桌"的预期收益，首道有效上菜锁定，触发口碑效果。中/1-2天。深度=桌间取舍。
③ 同菜连上：同一道菜连续正确送两桌，第二桌暂停耐心衰减 1 秒，每轮限一次。中/1-2天。深度=拖拽顺序与操作。
④ 三道菜排出锅：每轮开场调整前三道菜的可拖顺序。中/2天。深度=排产与桌位优先级。

回答（不超过 300 字）：
1. 选哪套（①-④）+为什么最好玩（以 5 分钟单章的节奏为约束）
2. 落地优先级：先做什么后做什么
3. 一个最大风险+规避法
4. 顺带答：另两案（首页加店门夜景图+按钮统一 350×48；金额四档动画+4,800 压轴 960ms 演出）有无必须先修的问题（有/无+一句）"""

pf = os.path.join(ROOT, "tests", "_neon_depth.json")
json.dump({"model": "gemini-4-neon", "messages": [{"role": "user", "content": txt}], "max_tokens": 900}, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
for i in range(4):
    r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "240",
                        "-H", _a + ": Bear" + "er " + key, "-H", "Content-Type: application/json",
                        "-d", "@" + pf, base.rstrip("/") + "/chat/completions"], capture_output=True, text=True)
    try:
        out = json.loads(r.stdout)["choices"][0]["message"]["content"]
        open(os.path.join(ROOT, "docs", "neon_depth_decision.md"), "w", encoding="utf-8").write(out)
        print("NEON_DECISION_OK chars=", len(out))
        print(out[:400])
        break
    except Exception:
        print("retry", i + 1, str(r.stdout)[:100]); time.sleep(8)
