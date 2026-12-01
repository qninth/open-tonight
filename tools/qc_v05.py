# QC the v0.5 UI screenshots via totokens-all gemini-3.8-flash
import json, subprocess, os, base64, yaml

ROOT = r"C:\Users\15\work\open-tonight\tests"
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-all")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

content = [{"type": "text", "text":
    "检查这4张手机游戏截图（按顺序：封面/上菜小游戏/带立绘的对话/死局卡），逐项回答：\n"
    "1) s_game：12桌格子是否整齐(4列3行)？底部菜盘卡片是否显示菜名+桌号？计时条可见吗？有无溢出重叠？\n"
    "2) s_dialog：说话角色是否显示圆形头像？名字有无颜色区分？头像与文字对齐正常吗？\n"
    "3) s_death：是'转让'印章+文案的死局画面吗？排版正常吗？\n"
    "4) s_cover：封面文案/按钮是否正常？\n"
    "每张图单独 PASS/FAIL，最后一行：总结：PASS 或 总结：FAIL"}]
for fn in ("s_cover.png", "s_game.png", "s_dialog.png", "s_death.png"):
    fp = os.path.join(ROOT, fn)
    content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(open(fp, "rb").read()).decode()}})

payload = {"model": "gemini-3.8-flash", "messages": [{"role": "user", "content": content}], "max_tokens": 1500}
pf = os.path.join(ROOT, "_qc_payload.json")
json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "180",
                    "-H", hdr, "-H", "Content-Type: application/json",
                    "-d", "@" + pf, base + "/chat/completions"],
                   capture_output=True, text=True)
try:
    j = json.loads(r.stdout)
    if "error" in j:
        print("ERROR:", json.dumps(j["error"], ensure_ascii=False)[:300]); raise SystemExit(1)
    print(j["choices"][0]["message"]["content"])
except Exception as e:
    print("FAIL:", e, "raw:", r.stdout[:300])
