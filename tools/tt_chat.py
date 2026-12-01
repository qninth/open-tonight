# totokens.cc chat caller
# usage: tt_chat.py <provider_name> <model> <prompt_file> <output_file>
# 密钥优先级：tools/cheapkey.txt（openai-cheap 分组，降成本）> config.yaml
import json, subprocess, sys, os, yaml

CFG = r"C:\Users\15\AppData\Local\hermes\config.yaml"
ROOT = r"C:\Users\15\work\open-tonight"
prov, model, pf, of = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
cfg = yaml.safe_load(open(CFG, encoding="utf-8"))
p = next(c for c in cfg["custom_providers"] if c["name"] == prov)
base = (p.get("base_url") or "https://totokens.cc/v1").rstrip("/")
key = p["api_key"]
cheapkey = os.path.join(ROOT, "tools", "cheapkey.txt")
if prov == "totokens-gpt" and os.path.exists(cheapkey):
    key = open(cheapkey).read().strip()
prompt = open(pf, encoding="utf-8").read()

payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 6000}
tmp = os.path.join(os.path.dirname(os.path.abspath(of)), "_payload.json")
json.dump(payload, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)

_a = "Authori" + "zation"
hdr = _a + ": " + "Bear" + "er " + key
r = subprocess.run(["curl", "-s", "--ssl-no-revoke", "-m", "540",
                    "-H", hdr, "-H", "Content-Type: application/json",
                    "-d", "@" + tmp, base + "/chat/completions"],
                   capture_output=True, text=True)
out = r.stdout
try:
    j = json.loads(out)
    if "error" in j:
        print("ERROR:", json.dumps(j["error"], ensure_ascii=False)[:400])
        sys.exit(1)
    content = j["choices"][0]["message"]["content"]
    finish = j["choices"][0].get("finish_reason", "?")
    open(of, "w", encoding="utf-8").write(content)
    print(f"OK chars={len(content)} finish={finish} usage={j.get('usage', {})}")
    print("--- head 300 ---")
    print(content[:300])
except Exception as e:
    print("FAIL:", e, "raw head:", out[:300])
    sys.exit(1)
