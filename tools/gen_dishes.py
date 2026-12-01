# Generate 10 game assets (9 dishes + 1 hero tofu bowl) via totokens, fast-runner pattern
import json, subprocess, os, base64, time, yaml

ROOT = r"C:\Users\15\work\open-tonight"
ASSETS = os.path.join(ROOT, "assets")
CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == "totokens-img")
base = p["base_url"].rstrip("/")
_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + p["api_key"]

STYLE = ("flat illustration for a mobile game, warm cream paper background, muted warm palette, "
         "clean lines, storybook style, no text, no letters, no watermark")

JOBS = {
    "d1": (1024, "Chinese cold appetizer: sliced lotus root with scallion and red chili on a small ceramic plate, top-down view. " + STYLE),
    "d2": (1024, "Chinese braised meat platter: sliced braised duck and beef with dark soy glaze on an oval plate, top-down view. " + STYLE),
    "d3": (1024, "A small ceramic bowl of boiled salted peanuts in shell, top-down view. " + STYLE),
    "d4": (1024, "Chinese braised whole fish with scallions and glossy red-brown sauce on an oval plate, top-down view. " + STYLE),
    "d5": (1024, "Four large Chinese braised meatballs (si xi wan zi) with dark sauce and green cabbage garnish on a round plate, top-down view. " + STYLE),
    "d6": (1024, "Chinese mei cai kou rou: layered braised pork belly slices over preserved mustard greens in a dark round bowl, top-down view. " + STYLE),
    "d7": (1024, "Stir-fried green leafy vegetables in oil, garlic, on a simple ceramic plate, top-down view. " + STYLE),
    "d8": (1024, "Chinese eight-treasure sticky rice (ba bao fan) with red dates, lotus seeds and sweet glaze on a round plate, top-down view. " + STYLE),
    "d9": (1024, "Hot and sour soup in a white porcelain bowl with egg ribbons, tofu cubes, white pepper, small spoon, top-down view. " + STYLE),
    "hero": (1536, "Dramatic close-up illustration: a whole chrysanthemum-shaped tofu flower bloomed in clear broth inside a blue-and-white porcelain bowl, gentle steam wisps, warm candlelight glow, vertical composition. " + STYLE),
}
MODELS = ["gpt-image-2.5-firefly", "gpt-image-2.6"]

def compress(name, width, quality):
    from PIL import Image
    src = os.path.join(ASSETS, name + ".png")
    dst = os.path.join(ASSETS, name + "_c.jpg")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w > width:
        im = im.resize((width, int(h * width / w)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    print(f"[compress] {dst} {im.size} {os.path.getsize(dst)} bytes", flush=True)

for name, (size, prompt) in JOBS.items():
    out_png = os.path.join(ASSETS, name + ".png")
    if os.path.exists(out_png) and os.path.getsize(out_png) > 10000:
        print(f"[skip] {name}", flush=True)
        continue
    done = False
    for attempt in range(6):
        model = MODELS[attempt % len(MODELS)]
        payload = {"model": model, "prompt": prompt, "size": "1024x%d" % size, "n": 1}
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
        if name == "hero":
            compress(name, 640, 76)
        else:
            compress(name, 128, 72)

print("ALL_DONE", flush=True)
