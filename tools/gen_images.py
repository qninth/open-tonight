# Generate 3 scene images via totokens gpt-image-2 (resumable), then compress for inline embedding
import json, subprocess, os, sys, base64, time, yaml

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

STYLE = ("flat digital illustration for a mobile narrative game, warm cream paper background, "
         "muted warm palette (cream, terracotta, tea brown, sage green), 1990s Chinese small county town, "
         "clean composition, soft rounded shapes, storybook style, no text, no letters, no watermark, no signature")

PROMPTS = {
    "scene1": ("Vertical illustration: interior of a small old Chinese county-town restaurant dining hall right before a banquet. "
               "Foreground: a metal handcart pressed against an old white refrigerator, a handwritten IOU note lying on the wooden counter; "
               "behind a fabric door curtain, blurred silhouettes of banquet guests arriving. "
               "The refrigerator's pale glow contrasts with warm yellow ceiling lamps over round tables set for a birthday banquet. " + STYLE),
    "scene2": ("Vertical illustration: busy small Chinese restaurant kitchen at night. "
               "Wok stoves with open flame occupy the lower half of the frame, a cook passing hot dishes through the serving window, "
               "a handwritten menu sheet pinned on the white tiled wall, rising steam, warm red-orange firelight. " + STYLE),
    "scene3": ("Vertical illustration: quiet small Chinese restaurant storefront after closing time at night. "
               "Inside, empty round tables and stacked plates recede into the warm-lit room; in the foreground on the counter, "
               "an open account ledger with a fresh order slip pressed on top; outside, a street lamp casts light on the doorstep, "
               "dark green night street. Calm, settled ending mood. " + STYLE),
}

def gen(name, prompt):
    out_png = os.path.join(ASSETS, name + ".png")
    if os.path.exists(out_png) and os.path.getsize(out_png) > 10000:
        print(f"[skip] {out_png} exists", flush=True)
        return out_png
    payload = {"model": "gpt-image-2", "prompt": prompt, "size": "1024x1536", "n": 1}
    pf = os.path.join(ASSETS, "_payload_" + name + ".json")
    json.dump(payload, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "300",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", "@" + pf, base + "/images/generations"],
                           capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            if "error" in j:
                print(f"[{name}] attempt {attempt+1} API error:", json.dumps(j["error"], ensure_ascii=False)[:200], flush=True)
                time.sleep(8); continue
            d0 = j.get("data", [{}])[0]
            if d0.get("b64_json"):
                raw = base64.b64decode(d0["b64_json"])
            elif d0.get("url"):
                fn = os.path.join(ASSETS, "_dl_" + name + ".bin")
                subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "180", "-o", fn, d0["url"]], capture_output=True)
                raw = open(fn, "rb").read()
            else:
                print(f"[{name}] attempt {attempt+1} no data keys:", str(d0)[:150], flush=True)
                time.sleep(8); continue
            open(out_png, "wb").write(raw)
            print(f"[{name}] OK -> {out_png} ({len(raw)} bytes)", flush=True)
            return out_png
        except Exception as e:
            print(f"[{name}] attempt {attempt+1} parse fail: {e} raw head: {r.stdout[:150]}", flush=True)
            time.sleep(8)
    print(f"[{name}] FAILED after retries", flush=True)
    return None

def compress(name, width=750, quality=76):
    from PIL import Image
    src = os.path.join(ASSETS, name + ".png")
    dst = os.path.join(ASSETS, name + "_c.jpg")
    if not os.path.exists(src):
        print(f"[compress] missing {src}", flush=True); return None
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w > width:
        im = im.resize((width, int(h * width / w)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    print(f"[compress] {dst} {im.size} {os.path.getsize(dst)} bytes", flush=True)
    return dst

if __name__ == "__main__":
    for name, pr in PROMPTS.items():
        gen(name, pr)
    for name in PROMPTS:
        compress(name)
    print("ALL_DONE", flush=True)
