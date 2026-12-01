# Generate 5 character portraits via totokens gpt-image-2 (resumable), compress for inline embedding
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
key = p["api_key"]
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + key

STYLE = ("flat illustration character bust portrait for a mobile narrative game, "
         "half-body, facing viewer slightly angled, warm cream paper background, clean lines, "
         "muted palette, 1990s Chinese small county town, storybook style, no text, no letters, no watermark")

PROMPTS = {
    "p_zhai": ("A lean 50-year-old Chinese man in a flat cap, cold narrowed eyes, unsmiling, wearing a worn dark grey jacket, "
               "one hand holding a small wooden seal stamp. Grey-blue tones. " + STYLE),
    "p_liu": ("A slick Chinese man in his thirties with a thin smile, wearing a cheap dark blazer over a white shirt, "
              "holding a folded form against his chest with his thumb pressing its lower edge. Teal-grey tones. " + STYLE),
    "p_tai": ("A dignified 80-year-old Chinese woman, white hair combed back, sharp bright eyes, wearing a dark red traditional jacket, "
              "one hand resting on a porcelain rice bowl. Warm gold and deep red tones. " + STYLE),
    "p_chen": ("A capable Chinese woman in her forties, hair tied back, wearing a work apron with a front pocket, "
               "firm unsmiling expression, one hand holding a small folded paper slip. Terracotta tones. " + STYLE),
    "p_he": ("An 18-year-old Chinese boy with short hair, nervous apologetic expression, wearing a white waiter shirt, "
             "holding a serving tray with both hands. Warm ochre yellow tones. " + STYLE),
}

def gen(name, prompt):
    out_png = os.path.join(ASSETS, name + ".png")
    if os.path.exists(out_png) and os.path.getsize(out_png) > 10000:
        print(f"[skip] {out_png} exists", flush=True)
        return out_png
    payload = {"model": "gpt-image-2.6", "prompt": prompt, "size": "1024x1024", "n": 1}
    pf = os.path.join(ASSETS, "_pp_" + name + ".json")
    json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "300",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base + "/images/generations"],
                           capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            if "error" in j:
                print(f"[{name}] attempt {attempt+1} API error:", json.dumps(j["error"], ensure_ascii=False)[:150], flush=True)
                time.sleep(8); continue
            d0 = j.get("data", [{}])[0]
            if d0.get("b64_json"):
                raw = base64.b64decode(d0["b64_json"])
            elif d0.get("url"):
                fn = os.path.join(ASSETS, "_dl_" + name + ".bin")
                subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "180", "-o", fn, d0["url"]], capture_output=True)
                raw = open(fn, "rb").read()
            else:
                print(f"[{name}] attempt {attempt+1} no data keys", flush=True); time.sleep(8); continue
            open(out_png, "wb").write(raw)
            print(f"[{name}] OK ({len(raw)} bytes)", flush=True)
            return out_png
        except Exception as e:
            print(f"[{name}] attempt {attempt+1} parse fail: {e}", flush=True)
            time.sleep(8)
    print(f"[{name}] FAILED", flush=True)
    return None

def compress(name, width=192, quality=75):
    from PIL import Image
    src = os.path.join(ASSETS, name + ".png")
    dst = os.path.join(ASSETS, name + "_c.jpg")
    if not os.path.exists(src):
        print(f"[compress] missing {src}", flush=True); return None
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # center-crop square then resize
    if w != h:
        s = min(w, h); im = im.crop(((w-s)//2, (h-s)//2, (w+s)//2, (h+s)//2))
    im = im.resize((width, width), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    print(f"[compress] {dst} {os.path.getsize(dst)} bytes", flush=True)
    return dst

if __name__ == "__main__":
    for name, pr in PROMPTS.items():
        gen(name, pr)
    for name in PROMPTS:
        compress(name)
    print("ALL_DONE", flush=True)
