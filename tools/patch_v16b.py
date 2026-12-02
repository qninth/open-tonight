# -*- coding: utf-8 -*-
# v0.16-B 金额分级动画：四档（≤699/700-999/1000-1999/≥2000 压轴）
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = [0]
def rep(old, new):
    global src
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n[0] += 1

# 1) moneyFx 分级 + 压轴演出
rep("""function moneyFx(kind, amount){
  var cnt = Math.max(3, Math.min(14, Math.round(Math.abs(amount) / 220)));
  coinBurst(kind, cnt);
  hudFlash(kind);
}""",
"""function moneyFx(kind, amount){
  var a = Math.abs(amount);
  var tier = a >= 2000 ? 4 : (a >= 1000 ? 3 : (a >= 700 ? 2 : 1));
  coinBurst(kind, [0, 3, 6, 8, 12][tier]);
  hudFlash(kind);
  if(tier >= 3){ bigAmount(kind, amount, tier); }
  if(tier === 4){ finaleGlow(kind); }
}
/* 大额定格字：中上部弹出→停留→收向现金格；点击任意处立即收 */
var _bigCard = null;
function bigAmount(kind, amount, tier){
  if(_bigCard){ _bigCard.remove(); _bigCard = null; }
  var hud = document.getElementById('hCash');
  var hr = hud ? hud.getBoundingClientRect() : {left: 300, top: 60, width: 60, height: 20};
  var el = document.createElement('div');
  el.className = 'bigamt ' + kind + (tier === 4 ? ' finale' : '');
  el.textContent = (kind === 'in' ? '+¥' : '−¥') + Math.abs(amount).toLocaleString();
  el.style.left = (window.innerWidth / 2) + 'px';
  el.style.top = (window.innerHeight * 0.34) + 'px';
  el.style.setProperty('--tx', (hr.left + hr.width / 2 - window.innerWidth / 2) + 'px');
  el.style.setProperty('--ty', (hr.top + 8 - window.innerHeight * 0.34) + 'px');
  document.body.appendChild(el);
  _bigCard = el;
  var kill = function(){
    if(!_bigCard) return;
    _bigCard.classList.add('skip');
    setTimeout(function(){ if(_bigCard){ _bigCard.remove(); _bigCard = null; } }, 180);
    document.removeEventListener('pointerdown', kill);
  };
  setTimeout(function(){ document.addEventListener('pointerdown', kill, { passive: true }); }, 60);
  setTimeout(kill, tier === 4 ? 900 : 640);
}
/* 压轴金光：屏幕边缘一圈薄金 + 装饰层微震 */
function finaleGlow(kind){
  var g = document.getElementById('goldring');
  if(g){
    g.classList.add('on', kind);
    setTimeout(function(){ g.classList.remove('on', 'in', 'out'); }, 1000);
  }
  SFX.rise();
}""")

# 2) SFX.rise（三音上行+清响）
rep("    fail: function(){ tone(196, 0.16, 'sawtooth', 0.06); tone(147, 0.2, 'sawtooth', 0.05, 0.12); },",
"""    fail: function(){ tone(196, 0.16, 'sawtooth', 0.06); tone(147, 0.2, 'sawtooth', 0.05, 0.12); },
    rise: function(){ tone(523, 0.09, 'triangle', 0.09); tone(659, 0.09, 'triangle', 0.09, 0.1); tone(784, 0.12, 'triangle', 0.1, 0.2); tone(1568, 0.1, 'triangle', 0.08, 0.46); },""")

# 3) coinBurst 粒子数按档（同时支持纸钞束粒子）
rep("function coinBurst(kind, n){\n  n = Math.max(3, Math.min(14, n | 0));",
"""function coinBurst(kind, n){
  n = Math.max(3, Math.min(14, n | 0));""")

# 纸钞粒子（第 4、9 颗换成纸钞图）
rep("    c.className = 'coin ' + (i % 3 === 1 ? 'img ' : '') + kind;",
    "    c.className = 'coin ' + (i % 3 === 1 ? 'img ' : (n >= 8 && (i === 3 || i === n - 2) ? 'note ' : '')) + kind;")

# 4) CSS：大额定格字 / 金圈 / 纸钞粒子
rep(".coinfly .coin.img{background:url({{COIN}}) center/contain no-repeat;box-shadow:none;}",
""".coinfly .coin.img{background:url({{COIN}}) center/contain no-repeat;box-shadow:none;}
.coinfly .coin.note{width:34px;height:22px;border-radius:3px;background:url({{CASH}}) center/contain no-repeat;box-shadow:0 2px 6px rgba(60,30,10,.3);}
.coinfly .coin.note::after{content:none;}
.bigamt{position:fixed;z-index:96;transform:translate(-50%,-50%);pointer-events:none;
  font-size:30px;font-weight:900;font-variant-numeric:tabular-nums;letter-spacing:1px;
  color:#A23414;background:rgba(255,249,240,.94);border:2px solid rgba(180,85,45,.4);
  padding:8px 18px;border-radius:12px;box-shadow:0 10px 30px rgba(60,30,20,.28);
  animation:bigIn .5s cubic-bezier(.2,1.3,.4,1) forwards, bigOut .28s ease-in .38s forwards;}
.bigamt.finale{font-size:38px;color:#8A5A0B;border-color:rgba(201,147,59,.6);
  animation:bigIn .5s cubic-bezier(.2,1.3,.4,1) forwards, bigOut .3s ease-in .62s forwards;}
.bigamt.skip{animation:bigSkip .18s ease-in forwards !important;}
@keyframes bigIn{0%{transform:translate(-50%,-50%) scale(.35);opacity:0}55%{transform:translate(-50%,-50%) scale(1.14);opacity:1}100%{transform:translate(-50%,-50%) scale(1);opacity:1}}
@keyframes bigOut{0%{transform:translate(-50%,-50%) scale(1);opacity:1}100%{transform:translate(-50%,-56%) scale(.5);opacity:0}}
@keyframes bigSkip{0%{opacity:1}100%{opacity:0;transform:translate(-50%,-56%) scale(.8)}}
#goldring{position:fixed;inset:0;pointer-events:none;z-index:94;opacity:0;transition:opacity .18s;}
#goldring.on{opacity:1;}
#goldring.in{background:radial-gradient(ellipse at center, transparent 58%, rgba(201,147,59,.34) 88%, rgba(160,110,30,.5) 100%);}
#goldring.out{background:radial-gradient(ellipse at center, transparent 62%, rgba(180,60,40,.3) 90%, rgba(140,40,25,.48) 100%);}
#goldring.on.in{animation:ringShake .12s;}
@keyframes ringShake{0%{transform:translate(2px,1px)}50%{transform:translate(-2px,-1px)}100%{transform:none}}""")

# 5) goldring DOM
rep('  <div id="slipbox"></div>',
    '  <div id="slipbox"></div>\n  <div id="goldring"></div>')

open(path, "w", encoding="utf-8").write(src)
print("V16B TIER FX spots:", n[0])
