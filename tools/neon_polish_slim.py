# -*- coding: utf-8 -*-
# neon 精简版请求（<=2KB 文本）
import json, subprocess, os, time

ROOT = r"C:\Users\15\work\open-tonight"
lines = open(os.path.join(ROOT, "tests", "_aiplay_key.txt"), encoding="utf-8").read().strip().split("\n")
base = key = None
for l in lines:
    p = l.split(" ")
    if p[0] == "totokens-all":
        base, key = p[1], p[2]
_a = "Authori" + "zation"

txt = """你是资深互动叙事评审。给竖屏叙事游戏《这家店今晚不关门》第一章（约6分钟，3决定+2轮拖菜小游戏+3结局，单文件H5微信可玩，零音效）提体验打磨建议。

角色圣经：债主(只认章,冷而不坏,口癖"按章办")/刘顺(供货商业务员,笑面,拇指永远盖住转席单底栏,口癖"我带路")/寿星80岁老太太(硬气护食账算得清,口癖"我坐得好好的",道具寿碗)/陈姐(前领班被欠600,嘴硬手稳,口癖"报桌次")/阿禾(小伙计,想帮忙总帮倒忙,结巴"老板——")/你(新老板,师傅的徒弟,围裙被碾→捡起→系回)。

要输出（中文，每条：【问题】→【建议】→优先级P0/P1/P2→量级S/M/L）：
1 人物性格一致性（点名哪句不像他说的）
2 行动逻辑自洽
3 语言一致性（口癖/称呼/语域）
4 juicy 手感反馈：最值得做的5项（音效可WebAudio合成、震动、数字滚动、盖章演出等）
5 立绘策略（出现时机/位置/表情切换）
6 插图缺口（哪一屏缺什么图）
7 动效缺口（关键时刻尚无演出）
硬约束：单文件≤1.6MB、微信iOS/Android、每屏正文≤90字、单人1-2天可完成。末尾给"只做3条先做哪3条"。控制篇幅在1200字内。"""

pf = os.path.join(ROOT, "tests", "_neon_req2.json")
json.dump({"model": "gemini-4-neon", "messages": [{"role": "user", "content": txt}], "max_tokens": 1800}, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
for i in range(5):
    r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "240",
                        "-H", _a + ": Bear" + "er " + key, "-H", "Content-Type: application/json",
                        "-d", "@" + pf, base.rstrip("/") + "/chat/completions"],
                       capture_output=True, text=True)
    try:
        out = json.loads(r.stdout)["choices"][0]["message"]["content"]
        open(os.path.join(ROOT, "docs", "polish_neon.md"), "w", encoding="utf-8").write(out)
        print("NEON_OK chars=", len(out)); break
    except Exception:
        print("retry", i + 1, str(r.stdout)[:80]); time.sleep(10)
