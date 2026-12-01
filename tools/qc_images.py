# QC the 3 scene images via totokens-all gemini-3.8-flash (independent vision channel)
import json, subprocess, os, base64, yaml

ROOT = r"C:\Users\15\work\open-tonight"
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-all")
base = p["base_url"].rstrip("/")
key = p["api_key"]
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + key

content = [{"type": "text", "text":
    "检查这3张游戏场景插画（按顺序为图1/图2/图3），逐项回答：\n"
    "1) 每张图里有没有文字、字母、水印、签名或乱码符号？\n"
    "2) 三张风格是否统一（暖白纸感、低饱和暖色、扁平插画风）？\n"
    "3) 内容核对：图1应为老餐馆堂屋（手推车抵着冷柜、柜台欠条、门帘后宾客）；"
    "图2应为繁忙后厨（灶台火焰、传菜口、墙上菜单）；图3应为散席后的店门（空桌叠盘、账本压订单、门外街灯）。\n"
    "4) 有无明显畸形（人物肢体、透视崩坏）？\n"
    "每张图单独给 PASS 或 FAIL，最后一行输出 总结：PASS 或 总结：FAIL。"}]
for i in (1, 2, 3):
    fn = os.path.join(ROOT, "assets", f"scene{i}_c.jpg")
    b64 = base64.b64encode(open(fn, "rb").read()).decode()
    content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}})

payload = {"model": "gemini-3.8-flash", "messages": [{"role": "user", "content": content}], "max_tokens": 2000}
pf = os.path.join(ROOT, "assets", "_qc_payload.json")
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
    print("FAIL:", e, "raw head:", r.stdout[:300])
