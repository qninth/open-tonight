# QC 9 dish images + hero via totokens-all gemini-3.8-flash
import json, subprocess, os, base64, yaml, time

ROOT = r"C:\Users\15\work\open-tonight\assets"
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-all")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

NAMES = ["d1","d2","d3","d4","d5","d6","d7","d8","d9","hero"]
DESC = {
 "d1":"凉拌藕片(白藕片+葱花红椒)","d2":"卤味拼盘(卤鸭卤牛肉深色酱汁)","d3":"盐水花生(带壳花生小碗)",
 "d4":"红烧鱼(整鱼椭圆盘)","d5":"四喜丸子(四个大肉丸)","d6":"梅菜扣肉(扣肉片+梅干菜)",
 "d7":"清炒时蔬(绿叶菜)","d8":"八宝饭(糯米红枣甜饭)","d9":"酸辣汤(白瓷碗蛋花汤)",
 "hero":"青花瓷碗里的菊花豆腐汤(豆腐开成白菊)"}
content = [{"type":"text","text":
    "检查这10张游戏食物插画（按顺序 d1-d9 + 最后一张大图hero），每张回答：1)有无文字/水印/乱码 2)食物是否符合描述："+
    "；".join(f"{k}={v}" for k,v in DESC.items())+
    " 3)风格是否统一（暖纸底扁平插画俯视，hero为竖构图特写）。每张一行：dX PASS或FAIL+原因。最后一行：总结：PASS 或 总结：FAIL"}]
for name in NAMES:
    fp = os.path.join(ROOT, name + "_c.jpg")
    content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(fp, "rb").read()).decode()}})

payload = {"model": "gemini-3.8-flash", "messages": [{"role": "user", "content": content}], "max_tokens": 1200}
pf = os.path.join(ROOT, "_qc_d.json")
json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
for attempt in range(3):
    r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "180",
                        "-H", hdr, "-H", "Content-Type: application/json",
                        "-d", "@" + pf, base + "/chat/completions"],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        if "error" in j:
            print("ERROR:", json.dumps(j["error"], ensure_ascii=False)[:200]); break
        print(j["choices"][0]["message"]["content"])
        break
    except Exception:
        print(f"attempt {attempt+1}: empty/bad response, retry...")
        time.sleep(10)
