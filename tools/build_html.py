# Inline base64 images into index.html -> dist/index.html
import base64, os, sys

ROOT = r"C:\Users\15\work\open-tonight"
SRC = os.path.join(ROOT, "src", "index.html")
DST = os.path.join(ROOT, "index.html")

html = open(SRC, encoding="utf-8").read()
for i in (1, 2, 3):
    src = os.path.join(ROOT, "assets", f"scene{i}_c.jpg")
    b64 = base64.b64encode(open(src, "rb").read()).decode()
    token = "{{IMG%d}}" % i
    if token not in html:
        print(f"!! token {token} not found in template")
        sys.exit(1)
    html = html.replace(token, "data:image/jpeg;base64," + b64)

PORTRAITS = {"P1": "p_zhai", "P2": "p_liu", "P3": "p_tai", "P4": "p_chen", "P5": "p_he"}
for tok, name in PORTRAITS.items():
    src = os.path.join(ROOT, "assets", f"{name}_c.jpg")
    if os.path.exists(src):
        b64 = base64.b64encode(open(src, "rb").read()).decode()
    else:
        # 占位：生成纯色块，等立绘落盘后重跑构建自动替换
        from PIL import Image
        colors = {"P1": (85, 96, 107), "P2": (63, 107, 107), "P3": (156, 107, 30), "P4": (180, 85, 45), "P5": (107, 139, 82)}
        import io
        im = Image.new("RGB", (48, 48), colors[tok])
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=80)
        b64 = base64.b64encode(buf.getvalue()).decode()
        print(f"!! placeholder used for {tok} ({name})")
    token = "{{%s}}" % tok
    if token not in html:
        print(f"!! token {token} not found in template")
        sys.exit(1)
    html = html.replace(token, "data:image/jpeg;base64," + b64)

if "{{" in html:
    print("!! unresolved tokens remain")
    sys.exit(1)

os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, "w", encoding="utf-8").write(html)
print(f"OK -> {DST} ({os.path.getsize(DST)} bytes)")
