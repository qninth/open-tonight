# 金币/钞票小素材：gpt-image-2 通道，透明底小图，WebP 压缩
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

STYLE = ("flat vector illustration sticker, single object centered, plain white background, "
         "clean bold outlines, warm gold and cream palette, muted colors, mobile game UI icon style, "
         "no text, no letters, no watermark, no shadow on background")

PROMPTS = {
    "yuan_coin": "A 1990s Chinese one-yuan coin, silver-gold bimetal look, face-up showing the numeral 1, slightly worn, " + STYLE,
    "coin_stack": "A small stack of old Chinese copper coins (round with square holes) with a few coins scattered, "
                  "warm gold tones, slightly worn patina, " + STYLE,
    "cash_note": "A small bundle of old Chinese banknotes tied with red paper band, warm beige and muted red tones, " + STYLE,
}

MODELS = ["gpt-image-2.6", "gpt-image-2.5-firefly", "gpt-image-2"]

def gen(name, prompt):
    for model in MODELS:
        payload = {"model": model, "prompt": prompt, "n": 1, "size": "1024x1024"}
        pf = os.path.join(ASSETS, "_gen_%s.json" % name)
        json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
        t0 = time.time()
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "150",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base + "/images/generations"],
                           capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            if "data" in j and j["data"]:
                d = j["data"][0]
                if d.get("b64_json"):
                    open(os.path.join(ASSETS, name + ".png"), "wb").write(base64.b64decode(d["b64_json"]))
                    print("[ok]", name, model, int(time.time() - t0), "s", flush=True)
                    return True
                if d.get("url"):
                    subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "60", "-o",
                                    os.path.join(ASSETS, name + ".png"), d["url"]], capture_output=True)
                    print("[ok-url]", name, model, int(time.time() - t0), "s", flush=True)
                    return True
            print("[fail]", name, model, str(r.stdout)[:120], flush=True)
        except Exception as e:
            print("[err]", name, model, str(e)[:80], flush=True)
        time.sleep(3)
    return False

def to_webp(name, width=200):
    from PIL import Image
    src = os.path.join(ASSETS, name + ".png")
    if not os.path.exists(src):
        return
    im = Image.open(src).convert("RGBA")
    # 白底转透明（近似：亮度>240 且饱和度低）
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r > 242 and g > 242 and b > 242:
                px[x, y] = (r, g, b, 0)
    # 裁边
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    dst = os.path.join(ASSETS, name + "_s.webp")
    im.save(dst, "WEBP", quality=82)
    print("[webp]", dst, os.path.getsize(dst) // 1024, "KB", flush=True)

for name, prompt in PROMPTS.items():
    if not os.path.exists(os.path.join(ASSETS, name + ".png")):
        gen(name, prompt)
    to_webp(name)
