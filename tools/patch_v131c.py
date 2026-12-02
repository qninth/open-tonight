# -*- coding: utf-8 -*-
# v0.13.1b 上菜回流修复：已上菜盘半透明占位，下一次手势开始时才折叠（回流永不发生在拖拽中）
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()

def rep(old, new):
    global src
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1)

# 1) serve()：去掉延时隐藏，只标记 done（CSS 半透明占位）
rep("""    card.classList.remove('sel');
    card.classList.add('done');
    setTimeout(function(){
      card.style.transition = 'opacity .25s, transform .25s';
      card.style.opacity = '0';
      card.style.transform = 'scale(.9)';
      setTimeout(function(){ card.style.display = 'none'; }, 260);
    }, 260);""",
"""    card.classList.remove('sel');
    card.classList.add('done');""")

# 2) bindDrag：手势开始时折叠所有已上菜盘（回流在手指按下瞬间，拖拽中零回流）
rep("""  card.addEventListener('pointerdown', function(e){
    if(card.classList.contains('done')) return;
    e.preventDefault();
    card.setPointerCapture(e.pointerId);""",
"""  card.addEventListener('pointerdown', function(e){
    if(card.classList.contains('done')) return;
    collapseDone();
    e.preventDefault();
    card.setPointerCapture(e.pointerId);""")

# 3) collapseDone 工具函数（插在 bindDrag 前）
rep("function bindDrag(card, g){",
"""function collapseDone(){
  document.querySelectorAll('.dish.done').forEach(function(d){
    d.style.display = 'none';
  });
}

function bindDrag(card, g){""")

# 4) revealBatch2 出锅时也折叠一次（腾出托盘空间给新批次）
rep("function revealBatch2(g){",
"""function revealBatch2(g){
  collapseDone();""")

# 5) CSS：done 态半透明占位（主样式区是纯 CSS，不是 JS 数组）
rep(".mg-tray{",
""".dish.done{opacity:.38;transform:scale(.94);pointer-events:none;}
.mg-tray{""")

open(path, "w", encoding="utf-8").write(src)
print("REFLOW FIX WROTE")
