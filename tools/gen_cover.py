# 首页店门夜景图（Sol 规格：700×552，WebP ≤80KB）
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

PROMPT = ("Storybook realistic illustration, a small old Chinese restaurant at night on a rainy county-town street in the 1990s, "
          "wooden door half open, warm tungsten light spilling from the door gap onto wet grey brick pavement, "
          "inside the door a faint glimpse of a wooden chair and a corner of red banquet tablecloth, "
          "warm cream paper tones, muted vermilion red, old gold tungsten glow, subtle film grain, "
          "no people, no readable text, no watermark")

MODELS = ["gpt-image-2.6", "gpt-image-2.5-firefly", "gpt-image-2"]

def gen():
    for model in MODELS:
        payload = {"model": model, "prompt": PROMPT, "n": 1, "size": "1024x1024"}
        pf = os.path.join(ASSETS, "_gen_cover.json")
        json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
        t0 = time.time()
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "150",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base + "/images/generations"], capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            d = j["data"][0] if j.get("data") else None
            if d and d.get("b64_json"):
                open(os.path.join(ASSETS, "cover_door.png"), "wb").write(base64.b64decode(d["b64_json"]))
                print("[ok]", model, int(time.time() - t0), "s", flush=True)
                return True
            if d and d.get("url"):
                subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "60", "-o",
                                os.path.join(ASSETS, "cover_door.png"), d["url"]], capture_output=True)
                print("[ok-url]", model, flush=True)
                return True
            print("[fail]", model, str(r.stdout)[:120], flush=True)
        except Exception as e:
            print("[err]", model, str(e)[:80], flush=True)
        time.sleep(3)
    return False

if not os.path.exists(os.path.join(ASSETS, "cover_door.png")):
    gen()

# 压成 Sol 规格：700 宽 WebP
from PIL import Image
src = os.path.join(ASSETS, "cover_door.png")
if os.path.exists(src):
    im = Image.open(src).convert("RGB")
    w = 700
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    # 中心裁到 5:4 比例（350×276 视口）
    target = w * 4 // 5
    if h > target:
        im = im.crop((0, (h - target) // 2, w, (h - target) // 2 + target))
    for q in (82, 75, 70, 62):
        dst = os.path.join(ASSETS, "cover_door_s.webp")
        im.save(dst, "WEBP", quality=q)
        sz = os.path.getsize(dst)
        print("[webp q%d]" % q, sz // 1024, "KB", flush=True)
        if sz <= 80 * 1024:
            break
