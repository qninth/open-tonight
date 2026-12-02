# -*- coding: utf-8 -*-
# v0.19 沉浸感：crossfade 场景切换 / 滚动锁 / 俯视圆桌+盘子 / 承诺开局弹框
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# ========== 1) FAST 标志 + stageSwap 交叉淡入 ==========
rep("function go(id){ S.node = id; save(); saveTick(); render(); }",
"""var FAST = location.search.indexOf('fast=1') >= 0;
function stageSwap(build){
  if(FAST){ build(); return; }
  var ghost = document.createElement('div');
  ghost.className = 'stghost';
  ghost.innerHTML = stage.innerHTML;
  build();
  stage.appendChild(ghost);
  requestAnimationFrame(function(){
    ghost.style.opacity = '0';
    setTimeout(function(){ if(ghost.parentNode){ ghost.parentNode.removeChild(ghost); } }, 340);
  });
}
function go(id){ S.node = id; save(); saveTick(); render(); }""")

# render() 各构建分支包 stageSwap
rep("""  if(nd.cover){ renderCover(); return; }
  if(nd.settle){ renderSettle(); return; }
  if(nd.game){ renderGame(nd); return; }
  if(nd.death){ renderDeath(nd); return; }
  if(nd.failcard){ renderFailEnd(nd); return; }""",
"""  if(nd.cover){ renderCover(); return; }
  if(nd.settle){ stageSwap(function(){ renderSettle(); }); return; }
  if(nd.game){ stageSwap(function(){ renderGame(nd); }); return; }
  if(nd.death){ stageSwap(function(){ renderDeath(nd); }); return; }
  if(nd.failcard){ stageSwap(function(){ renderFailEnd(nd); }); return; }""")

# 剧情分支：stage.innerHTML = '' 后的构建包进 swap
rep("""  stage.innerHTML = '';
  stage.classList.toggle('fb', nd.fb === '1988');
  if(nd.hero){""",
"""  stageSwap(function(){
  stage.innerHTML = '';
  stage.classList.toggle('fb', nd.fb === '1988');
  if(nd.hero){""")
# 找剧情构建的结束点：stage.appendChild(acts 之前的结束) —— 定位 stage.innerHTML 之后整段结尾（在 render() 尾部）
# 查看结构后再补右括号

open(path, "w", encoding="utf-8").write(src)
print("V19 PART1 spots:", n)
