# -*- coding: utf-8 -*-
# v0.17-A 对峙出牌（B）：s26 后三问，选证据，错则miss保底；s27/s28/s29 挂证据卡拍屏演出
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) s26 改道：摊牌后进入第一问
rep("""  /* 第六拍：让他把每桌八十念出来 */
  s26:{img:6, lines:[
    {t:'刘顺把转席单拍到报纸上。'},
    {sp:'刘顺', t:'\"汤做成花也没用。老姐姐的字，白纸黑字。福满楼十二桌留好了——我带路。\"'},
    {t:'他拖开一把椅子。满堂只响这一下。'}
  ], btn:'继续'},
""",
"""  /* 第六拍：让他把每桌八十念出来 */
  s26:{img:6, lines:[
    {t:'刘顺把转席单拍到报纸上。'},
    {sp:'刘顺', t:'\"汤做成花也没用。老姐姐的字，白纸黑字。福满楼十二桌留好了——我带路。\"'},
    {t:'他拖开一把椅子。满堂只响这一下。'}
  ], btn:'出牌', next:'q1'},

  q1:{img:6, lines:[
    {t:'满堂眼睛都在你身上。这一打，出哪张？'}
  ], btn:'选证据', choice:{
    a:{label:'月牙墨团', sub:'真签名旁，洇着月牙墨团', fb:'s27', apply:function(){}},
    b:{label:'县报头名', sub:'三十年前的报道', fb:'m1', apply:function(){ missDuel(); }},
    c:{label:'寿碗', sub:'老太太的碗', fb:'m1', apply:function(){ missDuel(); }}
  }},

  m1:{img:6, lines:[
    {t:'你话没落稳，刘顺把单子一收："报名片，救不了你的席。"'},
    {t:'老太太冷眼看着，把订席单推到你手边。'}
  ], btn:'继续', next:'s27'},

  q2:{img:6, lines:[
    {t:'他还在笑。第二打——货是谁改的？'}
  ], btn:'选证据', choice:{
    a:{label:'派货联', sub:'改派去向写得清楚', fb:'s28', apply:function(){}},
    b:{label:'急送联', sub:'今天的进货单', fb:'m2', apply:function(){ missDuel(); }},
    c:{label:'工资条', sub:'陈姐的欠条', fb:'m2', apply:function(){ missDuel(); }}
  }},

  m2:{img:6, lines:[
    {t:'刘顺笑出声："跑题了小老板。"'},
    {t:'阿禾把夹板塞进你手里。'}
  ], btn:'继续', next:'s28'},

  q3:{img:6, lines:[
    {t:'最后一打。他的拇指还压着底栏——压的什么？'}
  ], btn:'选证据', choice:{
    a:{label:'转席单底栏', sub:'他一直盖着的那一栏', fb:'s29', apply:function(){}},
    b:{label:'收条背面', sub:'定金两个字', fb:'m3', apply:function(){ missDuel(); }},
    c:{label:'工资条', sub:'陈姐的欠条', fb:'m3', apply:function(){ missDuel(); }}
  }},

  m3:{img:6, lines:[
    {t:'你伸手慢了半拍，他把底栏又压了压。'},
    {t:'老太太的寿碗，先落在了纸角上。'}
  ], btn:'继续', next:'s29'},
""")

# 2) s27/s28/s29 挂证据卡拍屏（正确路径才有演出）
rep("  s27:{img:6, lines:[\n    {t:'老太太把自己的订席单贴到转席单旁。'},",
    "  s27:{img:6, onEnter:function(){ cardFx('签名对比'); }, lines:[\n    {t:'老太太把自己的订席单贴到转席单旁。'},")
rep("  s28:{img:6, lines:[\n    {t:'你把派货联压在转席单上。改派去向和接席店，都写着「福满楼」。'},",
    "  s28:{img:6, onEnter:function(){ cardFx('派货联'); }, lines:[\n    {t:'你把派货联压在转席单上。改派去向和接席店，都写着「福满楼」。'},")
rep("  s29:{img:6, onEnter:function(){ showSlip(); }, lines:[",
    "  s29:{img:6, onEnter:function(){ cardFx('转席单底栏'); showSlip(); }, lines:[")

# 3) missDuel/cardFx/掌声 工具
rep("function showSlip(){",
"""function missDuel(){
  S.duelMisses = (S.duelMisses || 0) + 1;
}
function duelHits(){ return Math.max(0, 3 - (S.duelMisses || 0)); }
function cardFx(name){
  var el = document.createElement('div');
  el.className = 'cardfx';
  el.textContent = name;
  document.body.appendChild(el);
  SFX.stamp(); vib(20);
  setTimeout(function(){ el.remove(); }, 950);
}

function showSlip(){""")

# 4) 打赏结算（s30 onEnter：满堂彩赏钱，全中 900 口彩）
rep("""  s30:{img:6, lines:[
    {t:'老太太端起寿碗，接着喝汤。'},
    {t:'刘顺把露过字的底栏折进纸里，拇指沿折缝压了两遍。'},
    {t:'他贴着墙走出去。十二桌，一把椅子也没挪。'}
  ], btn:'继续'},
""",
"""  s30:{img:6, onEnter:function(){
      var hits = duelHits();
      if(hits === 3){ gain(900,'对峙满堂彩','老太太「赏你的——九百，长长久久。」'); SFX.applause(); }
      else if(hits === 2){ gain(400,'对峙打赏','老太太「打得不算齐，也赏。」'); }
    }, lines:[
    {t:'老太太端起寿碗，接着喝汤。'},
    {t:'刘顺把露过字的底栏折进纸里，拇指沿折缝压了两遍。'},
    {t:'他贴着墙走出去。十二桌，一把椅子也没挪。'}
  ], btn:'继续'},
""")

# 5) SFX.applause（掌声三连）
rep("    rise: function(){ tone(523, 0.09, 'triangle', 0.09); tone(659, 0.09, 'triangle', 0.09, 0.1); tone(784, 0.12, 'triangle', 0.1, 0.2); tone(1568, 0.1, 'triangle', 0.08, 0.46); },",
"""    rise: function(){ tone(523, 0.09, 'triangle', 0.09); tone(659, 0.09, 'triangle', 0.09, 0.1); tone(784, 0.12, 'triangle', 0.1, 0.2); tone(1568, 0.1, 'triangle', 0.08, 0.46); },
    applause: function(){ noise(0.3, 0.05, 900, 0.4); noise(0.3, 0.09, 1100, 0.5); noise(0.34, 0.13, 1300, 0.6); },""")

# 6) 新局清空 duelMisses
rep("flags: {coolerPaid:0, debtPromise:0, menuFull:0, menuSign:0, backpay:0, refund:0},\n  promises: [],",
    "flags: {coolerPaid:0, debtPromise:0, menuFull:0, menuSign:0, backpay:0, refund:0},\n  promises: [], duelMisses: 0,")

# 7) CSS 证据卡拍屏
rep("#delta .micon{",
""".cardfx{position:fixed;left:50%;top:34%;transform:translate(-50%,-50%) rotate(-3deg) scale(1.5);
  z-index:96;pointer-events:none;background:#FBF6EA;border:2.5px solid #B4552D;border-radius:10px;
  padding:12px 26px;font-size:20px;font-weight:900;color:#A23414;letter-spacing:3px;
  box-shadow:0 12px 34px rgba(60,30,15,.34);opacity:0;
  animation:cardHit .9s cubic-bezier(.2,1.2,.4,1) forwards;}
@keyframes cardHit{0%{transform:translate(-50%,-50%) rotate(-3deg) scale(1.5);opacity:0}
  22%{transform:translate(-50%,-50%) rotate(-3deg) scale(1.02);opacity:1}
  70%{opacity:1}
  100%{transform:translate(-50%,-50%) rotate(-3deg) scale(.96);opacity:0}}
#delta .micon{""")

open(path, "w", encoding="utf-8").write(src)
print("V17A DUEL spots:", n)
