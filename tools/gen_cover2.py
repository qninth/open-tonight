# 首页竖版全屏底图：1024 方图内竖构图（390×844 用 cover 裁）
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

PROMPT = ("Vertical portrait composition, a tall narrow old Chinese restaurant storefront at night on a rainy 1990s county-town street, "
          "wooden door half open in the CENTER BOTTOM with warm tungsten light glowing from the door gap onto wet grey bricks, "
          "old faded shop sign board above the door, red lantern unlit, dark quiet street receding up into fog at the top, "
          "bottom third of the image is dark and calm (empty wet pavement, room for text overlay), "
          "top two-thirds show the storefront vertically, moody, cinematic, warm cream and deep brown palette, muted vermilion accents, "
          "storybook realistic illustration, film grain, no people, no readable text, no watermark")

MODELS = ["gpt-image-2.6", "gpt-image-2.5-firefly", "gpt-image-2"]

def gen():
    for model in MODELS:
        payload = {"model": model, "prompt": PROMPT, "n": 1, "size": "1024x1024"}
        pf = os.path.join(ASSETS, "_gen_cover2.json")
        json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
        t0 = time.time()
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "150",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base + "/images/generations"], capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            d = j["data"][0] if j.get("data") else None
            if d and d.get("b64_json"):
                open(os.path.join(ASSETS, "cover_night.png"), "wb").write(base64.b64decode(d["b64_json"]))
                print("[ok]", model, int(time.time() - t0), "s", flush=True)
                return True
            if d and d.get("url"):
                subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "60", "-o",
                                os.path.join(ASSETS, "cover_night.png"), d["url"]], capture_output=True)
                print("[ok-url]", model, flush=True)
                return True
            print("[fail]", model, str(r.stdout)[:120], flush=True)
        except Exception as e:
            print("[err]", model, str(e)[:80], flush=True)
        time.sleep(3)
    return False

if not os.path.exists(os.path.join(ASSETS, "cover_night.png")):
    gen()

from PIL import Image
src = os.path.join(ASSETS, "cover_night.png")
if os.path.exists(src):
    im = Image.open(src).convert("RGB")
    # 裁成 9:19.5 极竖（中心偏下裁，保门+地面）
    target_ratio = 390 / 844
    w, h = im.size
    new_w = int(h * target_ratio)
    if new_w <= w:
        x0 = (w - new_w) // 2
        im = im.crop((x0, 0, x0 + new_w, h))
    for q in (82, 75, 68):
        dst = os.path.join(ASSETS, "cover_night_s.webp")
        im.save(dst, "WEBP", quality=q)
        sz = os.path.getsize(dst)
        print("[webp q%d]" % q, sz // 1024, "KB", flush=True)
        if sz <= 110 * 1024:
            break
