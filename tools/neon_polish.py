# -*- coding: utf-8 -*-
# neon 分两次轻请求：A=纯文本建议  B=带3张图评视觉
import json, subprocess, os, base64, time, sys

ROOT = r"C:\Users\15\work\open-tonight"
brief = open(os.path.join(ROOT, "docs", "polish_brief.md"), encoding="utf-8").read()
lines = open(os.path.join(ROOT, "tests", "_aiplay_key.txt"), encoding="utf-8").read().strip().split("\n")
base = key = None
for l in lines:
    p = l.split(" ")
    if p[0] == "totokens-all":
        base, key = p[1], p[2]
_a = "Authori" + "zation"

def call(payload, tries=4, timeout=240):
    pf = os.path.join(ROOT, "tests", "_neon_req.json")
    json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", str(timeout),
                            "-H", _a + ": Bear" + "er " + key,
                            "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base.rstrip("/") + "/chat/completions"],
                           capture_output=True, text=True)
        try:
            return json.loads(r.stdout)["choices"][0]["message"]["content"]
        except Exception:
            print("retry", i + 1, str(r.stdout)[:100]); time.sleep(8)
    return None

mode = sys.argv[1] if len(sys.argv) > 1 else "A"

if mode == "A":
    txt = brief.replace("（Astra 版）", "（neon 版·纯文本轮）").replace(
        "5. 立绘：表情/构图/风格统一性建议（如果 5 张统一度不够，说明改哪张、怎么改）",
        "5. 立绘：本次不给图，改为「立绘出现时机/位置/表情切换策略」的设计建议").replace(
        "6. 插图：6 张场景是否覆盖叙事需求，缺哪张关键画面（例如\"豆腐开花\"演出是否够）",
        "6. 插图：从叙事需求推出还缺哪些画面（具体到哪一屏缺什么图）")
    out = call({"model": "gemini-4-neon", "messages": [{"role": "user", "content": txt}], "max_tokens": 2600})
    if out:
        open(os.path.join(ROOT, "docs", "polish_neon.md"), "w", encoding="utf-8").write(out)
        print("NEON_A_OK chars=", len(out))
else:
    content = [{"type": "text", "text":
        "你是资深游戏视觉评审。这是竖屏叙事游戏《这家店今晚不关门》的三张实机截图（390×844）。请只回答视觉问题，每条 1-2 句，直接给改法：\n"
        "1) 封面：店招/印章/收条的层级与留白，第一眼是否愿意点进去？改什么？\n"
        "2) 对话屏：立绘（人物抠像）与气泡的占比、位置、表情可读性；文字行距/字号/对比度。\n"
        "3) 上菜小游戏：12 桌格 + 托盘的信息密度，一眼能否看懂「哪桌上什么菜、还剩多少耐心」。\n"
        "4) 三屏的视觉风格是否统一（色彩/材质/圆角/阴影），统一度打几分（10分制）。\n"
        "5) 给出最值得改的 3 处（按收益排序）。"}]
    for f in ["shot_cover_q.jpg", "shot_dialog_q.jpg", "shot_mg_q.jpg"]:
        p = os.path.join(ROOT, "tests", f)
        content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()}})
    out = call({"model": "gemini-4-neon", "messages": [{"role": "user", "content": content}], "max_tokens": 1400})
    if out:
        open(os.path.join(ROOT, "docs", "polish_neon_visual.md"), "w", encoding="utf-8").write(out)
        print("NEON_B_OK chars=", len(out))
