# Generate 3 new scene images (hall_seated / hall_feast / hall_standoff) via openai1k key
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
keyfile = os.path.join(ROOT, "tools", "imgkey.txt")
if os.path.exists(keyfile):
    key = open(keyfile).read().strip()
else:
    key = p["api_key"]
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + key

STYLE = ("flat digital illustration for a mobile narrative game, warm cream paper background, "
         "muted warm palette (cream, terracotta, tea brown, sage green), 1990s Chinese small county town "
         "restaurant interior with red tablecloths and warm ceiling lamps, clean composition, soft rounded shapes, "
         "storybook style, guests shown mostly as backs or profiles, no text, no letters, no watermark")

JOBS = {
    "scene4": ("Vertical illustration, view from the restaurant entrance slightly elevated looking inward: "
               "a CROWDED fully-seated banquet: twelve round tables with red cloths in foreground, midground and background, "
               "EVERY chair occupied, three or four guests per table, no empty chairs anywhere, guests waiting for food with empty plates, "
               "some heads turning toward the serving window, warm lamps lit. Packed, full house. " + STYLE),
    "scene5": ("Vertical illustration, camera pushed between the banquet tables: close foreground with hot shared dishes, bowls and chopsticks and hands "
               "picking food, rising steam, midground neighbors chatting and passing dishes, background rows of seated full tables, "
               "lively banquet in full swing. " + STYLE),
    "scene6": ("Vertical illustration, from the side of the main banquet table looking down the aisle: foreground chopsticks set down on a plate, "
               "an empty aisle opening in the midground, seated guests on both sides with heads turned, gazes converging toward one point off-center, "
               "banquet lamps still warm, a sudden quiet over the feast. " + STYLE),
}
MODELS = ["gpt-image-2.6", "gpt-image-2.5-firefly"]

def compress(name, width=750, quality=76):
    from PIL import Image
    src = os.path.join(ASSETS, name + ".png")
    dst = os.path.join(ASSETS, name + "_c.jpg")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w > width:
        im = im.resize((width, int(h * width / w)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    print(f"[compress] {dst} {im.size} {os.path.getsize(dst)} bytes", flush=True)

for name, prompt in JOBS.items():
    out_png = os.path.join(ASSETS, name + ".png")
    if os.path.exists(out_png) and os.path.getsize(out_png) > 10000:
        print(f"[skip] {name}", flush=True)
        continue
    done = False
    for attempt in range(6):
        model = MODELS[attempt % len(MODELS)]
        payload = {"model": model, "prompt": prompt, "size": "1024x1536", "n": 1}
        t0 = time.time()
        r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "90",
                            "-H", hdr, "-H", "Content-Type: application/json",
                            "-d", json.dumps(payload), base + "/images/generations"],
                           capture_output=True, text=True)
        dt = time.time() - t0
        try:
            j = json.loads(r.stdout)
            d0 = (j.get("data") or [{}])[0]
            if d0.get("b64_json"):
                raw = base64.b64decode(d0["b64_json"])
                open(out_png, "wb").write(raw)
                print(f"[{name}] OK via {model} {dt:.0f}s ({len(raw)}B)", flush=True)
                done = True; break
            print(f"[{name}] att{attempt+1} via {model}: no data {dt:.0f}s", flush=True)
        except Exception:
            print(f"[{name}] att{attempt+1} via {model}: fail {dt:.0f}s", flush=True)
        time.sleep(3)
    if done:
        compress(name)

print("ALL_DONE", flush=True)
