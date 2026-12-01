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

if "{{IMG" in html:
    print("!! unresolved tokens remain")
    sys.exit(1)

os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, "w", encoding="utf-8").write(html)
print(f"OK -> {DST} ({os.path.getsize(DST)} bytes)")
