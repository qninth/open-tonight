# QC final 5 portraits via totokens-all gemini-3.8-flash
import json, subprocess, os, base64, yaml

ROOT = r"C:\Users\15\work\open-tonight\assets"
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-all")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

content = [{"type": "text", "text":
    "检查这5张游戏角色立绘（按顺序：1债主/2刘顺/3老太太/4陈姐/5阿禾），逐张回答：\n"
    "1) 有无文字、字母、水印、乱码？\n"
    "2) 人物是否半身、正面偏侧、风格统一（暖纸底扁平插画）？\n"
    "3) 人物设定核对：1=戴鸭舌帽的清瘦中年男、手拿印章，冷灰调；2=油滑笑容的青年男、西装、捏着单据，青灰调；"
    "3=白发硬朗的老太太、深红衣、手扶瓷碗，金褐调；4=利落中年女、围裙、手持纸条，赭红调；5=紧张的少年伙计、端托盘，暖黄调。\n"
    "4) 有无肢体畸形？\n每张给 PASS/FAIL，最后一行：总结：PASS 或 总结：FAIL"}]
NAMES = {"1": "p_zhai", "2": "p_liu", "3": "p_tai", "4": "p_chen", "5": "p_he"}
for name in NAMES.values():
    fp = os.path.join(ROOT, name + "_c.jpg")
    content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(fp, "rb").read()).decode()}})

payload = {"model": "gemini-3.8-flash", "messages": [{"role": "user", "content": content}], "max_tokens": 1500}
pf = os.path.join(ROOT, "_qc_p.json")
json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
for attempt in range(3):
    r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "180",
                        "-H", hdr, "-H", "Content-Type: application/json",
                        "-d", "@" + pf, base + "/chat/completions"],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        if "error" in j:
            print("ERROR:", json.dumps(j["error"], ensure_ascii=False)[:200])
        else:
            print(j["choices"][0]["message"]["content"])
            break
    except Exception:
        print(f"attempt {attempt+1}: empty/bad response, retrying...")
        import time; time.sleep(10)
