# -*- coding: utf-8 -*-
# v0.18 老字号最后一夜：1988 鼎盛闪回3屏 + 拆迁 stakes + 散伙饭 + 结尾回扣
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) 闪回三屏 + s00 重写 + s01/s02 改写
rep("""  s00:{img:0, cover:false, lines:[""",
"""  /* 1988 鼎盛闪回 */
  s00p1:{img:4, fb:'1988', lines:[
    {t:'1988年，回春楼。十二桌坐满了，来晚的人端着碗站在门槛上。'}
  ], btn:'继续'},

  s00p2:{img:3, fb:'1988', lines:[
    {t:'县长题了三个字：回春楼。揭匾那天，半条街的人都来了。'}
  ], btn:'继续'},

  s00p3:{img:0, hero:true, fb:'1988', lines:[
    {t:'许立春端出一盘开花豆腐。第二天，订席的人进门就问：许师傅在吗？'}
  ], btn:'继续'},

  s00:{img:0, cover:false, lines:[""")

open(path, "w", encoding="utf-8").write(src)
print("STEP1 OK", n)
