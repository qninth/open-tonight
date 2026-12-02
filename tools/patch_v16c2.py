# -*- coding: utf-8 -*-
# v0.16-C 追加接线：选择时记录承诺 / 游戏结束验收 / 新局清空
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

rep("""            showDealConfirm(function(){
              ch.apply();""",
"""            showDealConfirm(function(){
              ch.apply();
              addPromise(ch.promise);""")

rep("""          if(ch.extra){ S.flags.extraOrder = 1; }
          ch.apply();""",
"""          if(ch.extra){ S.flags.extraOrder = 1; }
          ch.apply();
          addPromise(ch.promise);""")

rep("""function gameSuccess(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  gameState = null; window.__mg = null;""",
"""function gameSuccess(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  settlePromises(gameState.gameKey, gameState, true);
  gameState = null; window.__mg = null;""")

rep("""function gameFail(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  var wrap = stage.querySelector('.mg');""",
"""function gameFail(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  settlePromises(gameState.gameKey, gameState, false);
  var wrap = stage.querySelector('.mg');""")

old_flags = "flags: {coolerPaid:0, debtPromise:0, menuFull:0, menuSign:0, backpay:0, refund:0},"
new_flags = old_flags + "\n  promises: [],"
cnt = src.count(old_flags)
assert cnt >= 2, "flags lines: " + str(cnt)
src = src.replace(old_flags, new_flags)
n += cnt

open(path, "w", encoding="utf-8").write(src)
print("V16C WIRED spots:", n)
