# -*- coding: utf-8 -*-
# v0.13.1 试玩反馈修复：s09口碑反转 / 许立春铺垫 / 收条闭环 / 换菜g2菜名一致 / 上菜压力 / 结算口碑构成
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()

def rep(old, new, cnt=1):
    global src
    assert old in src, "MISS:" + old[:60]
    src = src.replace(old, new, cnt)

# 1) s09 平衡：保原菜单(急送)=口碑3，换招牌菜=省钱+招牌剧情但口碑2
rep("S.rep = Math.max(0, (S.flags.menuSign ? 3 : 2) + (S.flags.refund ? 1 : 0) - (S.complaints || []).length);",
    "S.rep = Math.max(0, (S.flags.menuSign ? 2 : 3) + (S.flags.refund ? 1 : 0) - (S.complaints || []).length);")

# 2) 许立春铺垫（s01 收条落款带名，s35 验收栏回收）
rep("{t:'落款是师傅的名字。这钱，早随他埋进了土里。'}",
    "{t:'落款三个字：许立春。你师傅。这钱，早随他埋进了土里。'}")

# 3) 收条闭环（s31 老太太付钱时收条回归）
rep("{sp:'阿禾', t:'\"十、十二桌，齐！\"'}\n  ], btn:'继续'},\n\n  s32:",
    "{sp:'阿禾', t:'\"十、十二桌，齐！\"'},\n    {t:'她把那张三十年前的收条，压在了订席单角上。账，两清。'}\n  ], btn:'继续'},\n\n  s32:")

# 4) 换菜路 g2 菜名与剧情一致（鱼没到，就别上红烧鱼）
rep("function mgDefFor(key){\n  var def = MG_DEFS[key];\n  if(key === 'g2' && S.flags.backpay) def = MG_DEFS.g2a;",
    "var SIGN_NAMES = {D4:'古法酱肉', D5:'菊花豆腐', D6:'秘制肘子'};\nfunction mgDefFor(key){\n  var def = MG_DEFS[key];\n  if(key === 'g2' && S.flags.backpay) def = MG_DEFS.g2a;\n  if(key === 'g2' && S.flags.menuSign){\n    def = JSON.parse(JSON.stringify(def));\n    def.dishes = def.dishes.map(function(d){ return SIGN_NAMES[d[2]] ? [SIGN_NAMES[d[2]], d[1], d[2]] : d; });\n  }")

# 5) 上菜压力：g2/g2a 耐心收紧 2 秒（g1 不动，保 test_v11 催菜链断言）
rep("g2:{title:'最后几盘，自己扛住', time:18, key:6,\n      dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],\n      pat:{base:13, key:14, riskT:9, risk:[]}}",
    "g2:{title:'最后几盘，自己扛住', time:18, key:6,\n      dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],\n      pat:{base:11, key:12, riskT:9, risk:[]}}")
rep("g2a:{title:'有人替你接住火候', time:18, key:6,\n      dishes:[['红烧鱼',1,'D4'],['梅菜扣肉',6,'D6'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],\n      pat:{base:15, key:16, riskT:11, risk:[]}}",
    "g2a:{title:'有人替你接住火候', time:18, key:6,\n      dishes:[['红烧鱼',1,'D4'],['梅菜扣肉',6,'D6'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],\n      pat:{base:13, key:14, riskT:10, risk:[]}}")

# 6) 结算页：口碑构成一行（数字可复盘）
rep("'<div class=\"sh\">今晚的账</div>'+\n    '<div class=\"sh2\">第一夜 · 十二桌</div>'+",
    "'<div class=\"sh\">今晚的账</div>'+\n    '<div class=\"sh2\">第一夜 · 十二桌 · 口碑 '+S.rep+'</div>'+\n    '<div class=\"sh2\" style=\"font-size:11px\">'+tierWhy+'</div>'+'")

open(path, "w", encoding="utf-8").write(src)
print("GAME PATCH v13.1 WROTE")

# 同步 test_paths 期望口碑档（急送=3 换菜=2 反转）
p2 = r"C:\Users\15\work\open-tonight\tests\test_paths.cjs"
t = open(p2, encoding="utf-8").read()
old = """const EXPECT = {
  AAA: { cash: 4100, tier: '街坊认你了' },
  AAB: { cash: 4340, tier: '有回头客' },
  ABA: { cash: 4400, tier: '有回头客' },
  ABB: { cash: 4640, tier: '街坊记住了' },
  BAA: { cash: 3900, tier: '街坊认你了' },
  BAB: { cash: 4140, tier: '有回头客' },
  BBA: { cash: 4200, tier: '有回头客' },
  BBB: { cash: 4440, tier: '街坊记住了' },
};"""
new = """const EXPECT = {
  AAA: { cash: 4100, tier: '有回头客' },
  AAB: { cash: 4340, tier: '街坊记住了' },
  ABA: { cash: 4400, tier: '街坊认你了' },
  ABB: { cash: 4640, tier: '有回头客' },
  BAA: { cash: 3900, tier: '有回头客' },
  BAB: { cash: 4140, tier: '街坊记住了' },
  BBA: { cash: 4200, tier: '街坊认你了' },
  BBB: { cash: 4440, tier: '有回头客' },
};"""
assert old in t
t = t.replace(old, new, 1)
open(p2, "w", encoding="utf-8").write(t)
print("TEST_PATHS EXPECT SYNCED")
