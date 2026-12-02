# -*- coding: utf-8 -*-
# v0.13.1 收条闭环强化：定金物证反转
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
old = "{t:'她把那张三十年前的收条，压在了订席单角上。账，两清。'}"
new = "{t:'她翻过那张收条——背面两个字：定金。她把它按在订席单上。账，两清。'}"
assert old in src
src = src.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(src)
print("S31 DEPOSIT REVEAL WROTE")
