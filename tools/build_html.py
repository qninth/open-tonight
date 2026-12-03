# Inline base64 images into index.html -> dist/index.html
import base64, os, sys

ROOT = r"C:\Users\15\work\open-tonight"
SRC = os.path.join(ROOT, "src", "index.html")
DST = os.path.join(ROOT, "index.html")

html = open(SRC, encoding="utf-8").read()
for i in (1, 2, 3, 4, 5, 6):
    src = os.path.join(ROOT, "assets", f"scene{i}_c.jpg")
    if os.path.exists(src):
        b64 = base64.b64encode(open(src, "rb").read()).decode()
    else:
        from PIL import Image
        import io
        im = Image.new("RGB", (48, 64), (234, 224, 204))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=80)
        b64 = base64.b64encode(buf.getvalue()).decode()
        print(f"!! placeholder used for IMG{i}")
    token = "{{IMG%d}}" % i
    if token not in html:
        print(f"!! token {token} not found in template")
        sys.exit(1)
    html = html.replace(token, "data:image/jpeg;base64," + b64)

PORTRAITS = {"P1": "p_zhai", "P2": "p_liu", "P3": "p_tai", "P4": "p_chen", "P5": "p_he"}
PCOLORS = {"P1": (85, 96, 107), "P2": (63, 107, 107), "P3": (156, 107, 30), "P4": (180, 85, 45), "P5": (107, 139, 82)}

def inline_token(html, token, path, color=(201, 161, 90), size=48):
    """有文件用文件；没有生成纯色占位块，不阻断构建。"""
    if os.path.exists(path):
        b64 = base64.b64encode(open(path, "rb").read()).decode()
    else:
        from PIL import Image
        import io
        im = Image.new("RGB", (size, size), color)
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=80)
        b64 = base64.b64encode(buf.getvalue()).decode()
        print(f"!! placeholder used for {token}")
    if token not in html:
        print(f"!! token {token} not found in template")
        sys.exit(1)
    return html.replace(token, "data:image/jpeg;base64," + b64)

for tok, name in PORTRAITS.items():
    html = inline_token(html, "{{%s}}" % tok, os.path.join(ROOT, "assets", f"{name}_c.jpg"),
                        PCOLORS.get(tok, (201, 161, 90)), 48)

DISHES = {"D1": "d1", "D2": "d2", "D3": "d3", "D4": "d4", "D5": "d5",
          "D6": "d6", "D7": "d7", "D8": "d8", "D9": "d9"}
for tok, name in DISHES.items():
    html = inline_token(html, "{{%s}}" % tok, os.path.join(ROOT, "assets", f"{name}_c.jpg"),
                        (196, 178, 140), 64)

html = inline_token(html, "{{HERO}}", os.path.join(ROOT, "assets", "hero_c.jpg"),
                    (232, 224, 205), 320)

WEBP_TOKENS = {"COIN": "yuan_coin_s.webp", "CASH": "cash_note_s.webp", "NIGHT": "cover_night_s.webp"}
for tok, fn in WEBP_TOKENS.items():
    path = os.path.join(ROOT, "assets", fn)
    if os.path.exists(path):
        b64 = base64.b64encode(open(path, "rb").read()).decode()
    else:
        from PIL import Image
        import io
        im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        buf = io.BytesIO(); im.save(buf, "WEBP")
        b64 = base64.b64encode(buf.getvalue()).decode()
        print(f"!! placeholder used for {tok}")
    t = "{{%s}}" % tok
    if t not in html:
        print(f"!! token {t} not found in template")
        sys.exit(1)
    html = html.replace(t, "data:image/webp;base64," + b64)

if "{{" in html:
    print("!! unresolved tokens remain")
    sys.exit(1)

os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, "w", encoding="utf-8").write(html)
print(f"OK -> {DST} ({os.path.getsize(DST)} bytes)")
