#!/bin/bash
# Create GitHub repo qninth/open-tonight, push, enable Pages (token from GCM, never printed)
set -e
cd /c/Users/15/work/open-tonight

cred=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill)
tk=$(echo "$cred" | grep '^password=' | cut -d= -f2)
[ -n "$tk" ] || { echo "NO_TOKEN"; exit 1; }
_a="Authorization"
_h="$_a: Bearer $tk"

# 1. create repo (ignore 422 already-exists)
resp=$(curl -s --ssl-no-revoke -X POST https://api.github.com/user/repos \
  -H "$_h" -H "Content-Type: application/json" \
  -d '{"name":"open-tonight","description":"这家店今晚不关门 · 竖屏叙事+轻经营 demo","homepage":"https://qninth.github.io/open-tonight/","has_wiki":false,"has_projects":false}')
echo "create: $(echo "$resp" | grep -o '"full_name": *"[^"]*"' | head -1)"
msg=$(echo "$resp" | grep -o '"message": *"[^"]*"' | head -1 || true)
[ -n "$msg" ] && echo "msg: $msg"

# 2. remote + push
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/qninth/open-tonight.git
git push -u origin main 2>&1 | tail -3

# 3. enable pages from main /
pres=$(curl -s --ssl-no-revoke -X POST https://api.github.com/repos/qninth/open-tonight/pages \
  -H "$_h" -H "Content-Type: application/json" \
  -d '{"source":{"branch":"main","path":"/"}}')
echo "pages: $(echo "$pres" | grep -o '"html_url": *"[^"]*"' | head -1)"
pmsg=$(echo "$pres" | grep -o '"message": *"[^"]*"' | head -1 || true)
[ -n "$pmsg" ] && echo "pmsg: $pmsg"
echo DONE
