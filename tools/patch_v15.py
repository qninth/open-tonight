# -*- coding: utf-8 -*-
# v0.15.0 金钱反馈系统：金币飞入/飞出 + HUD 脉冲 + 大号飘字 + 选项金额强化 + 结算行图标
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = [0]

def rep(old, new):
    global src
    if old not in src:
        print("!!MISS:", old[:70].replace("\n", " "))
        return
    src = src.replace(old, new, 1)
    n[0] += 1

# ---------- 1) 动画系统 JS（插在 SFX 模块后） ----------
rep("""function sealFx(){""",
"""/* ---------- 金钱反馈：金币飞行 + HUD 脉冲 ---------- */
function hudFlash(kind){
  var hud = document.getElementById('hCash');
  if(!hud) return;
  var cell = hud.closest('.cell') || hud;
  cell.classList.remove('f-g', 'f-r');
  void cell.offsetWidth;
  cell.classList.add(kind === 'in' ? 'f-g' : 'f-r');
  setTimeout(function(){ cell.classList.remove('f-g', 'f-r'); }, 640);
}
function coinBurst(kind, n){
  n = Math.max(3, Math.min(14, n | 0));
  var hud = document.getElementById('hCash');
  if(!hud) return;
  var r = hud.getBoundingClientRect();
  var tx = r.left + r.width / 2, ty = r.top + r.height / 2;
  var layer = document.createElement('div');
  layer.className = 'coinfly';
  document.body.appendChild(layer);
  for(var i = 0; i < n; i++){
    var c = document.createElement('i');
    c.className = 'coin ' + kind;
    var sx, sy, ex, ey;
    if(kind === 'in'){
      sx = window.innerWidth * (0.22 + Math.random() * 0.56);
      sy = window.innerHeight * (0.52 + Math.random() * 0.3);
      ex = tx; ey = ty;
    } else {
      sx = tx + (Math.random() * 26 - 13);
      sy = ty;
      ex = window.innerWidth * (0.16 + Math.random() * 0.68);
      ey = window.innerHeight * (0.7 + Math.random() * 0.22);
    }
    c.style.left = sx + 'px';
    c.style.top = sy + 'px';
    c.style.setProperty('--dx', (ex - sx) + 'px');
    c.style.setProperty('--dy', (ey - sy) + 'px');
    c.style.animationDelay = (i * 0.05) + 's';
    layer.appendChild(c);
  }
  setTimeout(function(){ layer.remove(); }, 1500);
}
function moneyFx(kind, amount){
  var cnt = Math.max(3, Math.min(14, Math.round(Math.abs(amount) / 220)));
  coinBurst(kind, cnt);
  hudFlash(kind);
}
function sealFx(){""")

# ---------- 2) pay/gain 挂金币动画 ----------
rep("function pay(n, t, e, silent){ S.cash -= n; S.ledger.push({a:-n, t:t, e:e}); if(!silent){ toastCash(-n); SFX.pay(); } }",
    "function pay(n, t, e, silent){ S.cash -= n; S.ledger.push({a:-n, t:t, e:e}); if(!silent){ toastCash(-n); SFX.pay(); moneyFx('out', n); } }")
rep("function gain(n, t, e){ S.cash += n; S.ledger.push({a:n, t:t, e:e}); toastCash(+n); SFX.cash(); }",
    "function gain(n, t, e){ S.cash += n; S.ledger.push({a:n, t:t, e:e}); toastCash(+n); SFX.cash(); moneyFx('in', n); }")

# ---------- 3) 飘字升级：带图标、弹入、上浮 ----------
rep("""function toastCash(d){
  var el = document.getElementById('delta');
  el.textContent = (d>0?'+':'') + d.toLocaleString() + ' 元';
  el.className = 'show ' + (d>0?'pos':'neg');
  clearTimeout(el._t);
  el._t = setTimeout(function(){ el.className = ''; }, 2600);
}""",
"""function toastCash(d){
  var el = document.getElementById('delta');
  el.innerHTML = '<span class="micon">¥</span>' + (d > 0 ? '+' : '') + d.toLocaleString() + ' 元';
  el.className = 'show pop ' + (d > 0 ? 'pos' : 'neg');
  clearTimeout(el._t);
  clearTimeout(el._t2);
  el._t2 = setTimeout(function(){ el.classList.remove('pop'); }, 420);
  el._t = setTimeout(function(){ el.className = ''; }, 2600);
}""")

# ---------- 4) 选项金额强化（渲染 sub 时高亮金额） ----------
rep("""      b.innerHTML = escapeHtml(c.label) + '<span class="sub">'+escapeHtml(c.sub)+'</span>';""",
"""      var subTxt = escapeHtml(c.sub || '')
        .replace(/(−\\d[\\d,]*|＋\\d[\\d,]*|−?\\d[\\d,]*\\s*元|\\+\\d[\\d,]*)/g, '<b class="px">$1</b>');
      b.innerHTML = escapeHtml(c.label) + '<span class="sub">' + subTxt + '</span>';""")

# ---------- 5) 结算行金额图标 ----------
rep("'<span class=\"a '+cls+'\">'+sign+' '+fmt(Math.abs(l.a))+' 元</span></div>'+",
    "'<span class=\"a '+cls+'\"><i class=\"mi\">¥</i>'+sign+' '+fmt(Math.abs(l.a))+' 元</span></div>'+")

# ---------- 6) CSS ----------
rep("#delta.show{opacity:1;transform:translateY(6px);}",
"""#delta{display:flex;align-items:center;gap:4px;font-size:21px;letter-spacing:.5px;text-shadow:0 1px 0 rgba(255,255,255,.6);}
#delta .micon{display:inline-flex;align-items:center;justify-content:center;width:19px;height:19px;border-radius:50%;font-size:11px;font-weight:800;color:#8A5A0B;background:radial-gradient(circle at 34% 28%,#FFEFB8,#EDC25A 52%,#B8862A);box-shadow:0 1px 3px rgba(120,80,10,.35);font-style:normal;}
#delta.neg .micon{color:#5E2A1B;background:radial-gradient(circle at 34% 28%,#F3D2C6,#C97B62 52%,#8C4B36);}
#delta.pop{animation:deltaPop .4s cubic-bezier(.2,1.4,.4,1);}
@keyframes deltaPop{0%{transform:scale(.4) translateY(2px);opacity:0}60%{transform:scale(1.18) translateY(4px);opacity:1}100%{transform:scale(1) translateY(6px)}}
.coinfly{position:fixed;inset:0;pointer-events:none;z-index:95;overflow:hidden;}
.coinfly .coin{position:absolute;width:20px;height:20px;border-radius:50%;font-style:normal;
  background:radial-gradient(circle at 34% 28%,#FFEFB8,#EDC25A 52%,#B8862A);
  box-shadow:0 1px 4px rgba(120,80,10,.35),inset 0 0 0 1.5px rgba(255,255,255,.4);
  display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;color:#8A5A0B;
  animation:coinIn .68s cubic-bezier(.22,.9,.3,1) forwards;}
.coinfly .coin::after{content:'¥';}
.coinfly .coin.out{background:radial-gradient(circle at 34% 28%,#F3D2C6,#C97B62 52%,#8C4B36);color:#5E2A1B;animation-name:coinOut;}
@keyframes coinIn{0%{transform:translate(0,0) scale(.4) rotate(0);opacity:0}18%{opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1) rotate(180deg);opacity:0}}
@keyframes coinOut{0%{transform:translate(0,0) scale(1) rotate(0);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(.85) rotate(-160deg);opacity:0}}
.cell.f-g{animation:hudG .62s ease-out;}
.cell.f-r{animation:hudR .62s ease-out;}
@keyframes hudG{0%{box-shadow:inset 0 0 0 2px rgba(76,154,90,.85);background:rgba(76,154,90,.13)}100%{box-shadow:none;background:transparent}}
@keyframes hudR{0%{box-shadow:inset 0 0 0 2px rgba(180,85,45,.9);background:rgba(180,85,45,.15)}100%{box-shadow:none;background:transparent}}
.btn .sub b.px{font-weight:800;color:#B4552D;}
.btn .sub b.px[data-pos]{color:#3E8E4A;}
.lrow .a .mi{font-style:normal;font-size:10px;opacity:.55;margin-right:2px;}""")

open(path, "w", encoding="utf-8").write(src)
print("V15 PATCHED spots:", n[0])
