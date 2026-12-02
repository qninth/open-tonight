# -*- coding: utf-8 -*-
# v0.14.0 体验打磨（Astra+neon 清单落地）：
# 1 台词修订8处 2 WebAudio合成音效 3 落盘震动+错误回弹 4 现金滚动 5 盖章演出 6 转席单底栏特写 7 静音开关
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

# ========== 1) 台词修订（Astra 逐句） ==========
rep("{sp:'债主', t:'\"都看看——连他师傅的围裙都保不住。\"'}",
    "{sp:'债主', t:'\"封条贴上柜门了。今晚结不清，明早柜子归我。\"'}")
rep("{sp:'债主', t:'\"你蹲下捡啊。客人都等着看你怎么当老板。\"'}",
    "{sp:'债主', t:'\"围裙是你师傅的。它压着我轮子了——捡起来。\"'}")
rep("{sp:'阿禾', t:'\"东西齐了，开火！\"'}",
    "{sp:'阿禾', t:'\"老板——菜齐了，灶空着！\"'}")
rep("{sp:'老太太', t:'\"哎哟，端个盘子都端不稳。这店，还能开下去吗？\"'}",
    "{sp:'老太太', t:'\"先把盘搁稳。十二桌还等着呢。\"'}")
rep("{sp:'陈姐', t:'\"他跑了十趟。你骂谁？\"'}",
    "{sp:'陈姐', t:'\"他跑了十趟。你冲谁嚷？阿禾，空盘给我。\"'}")
rep("{sp:'你', t:'\"都听见了。我现在认一笔。\"'}",
    "{sp:'你', t:'\"陈姐，六百是师傅欠的。这笔我认。\"'}")
rep("{sp:'陈姐', t:'\"这笔平了——师傅欠的账，徒弟清了。报桌次，一到四桌，先上热菜。\"'}",
    "{sp:'陈姐', t:'\"六百，收齐。报桌次。一到四，先上热菜。\"'}")
rep("{sp:'刘顺', t:'\"汤做成花也没用！老姐姐的字，白纸黑字——十二桌，归福满楼！走！\"'}",
    "{sp:'刘顺', t:'\"汤做成花也没用。老姐姐的字，白纸黑字。福满楼十二桌留好了——我带路。\"'}")
rep("{sp:'老太太', t:'\"我坐得好好的。\"'}\n  ], btn:'继续'},\n\n  s09:{",
    "{sp:'老太太', t:'\"我这一桌，谁来也搬不动。\"'}\n  ], btn:'继续'},\n\n  s09:{")

# ========== 2) 音效模块（插在 fmt 之后） ==========
rep("function fmt(n){ return n.toLocaleString('zh-CN'); }",
"""function fmt(n){ return n.toLocaleString('zh-CN'); }
function vib(p){ try{ if(navigator.vibrate) navigator.vibrate(p); }catch(e){} }
/* ---------- 音效：WebAudio 程序化合成，零体积 ---------- */
var SFX = (function(){
  var ctx = null, muted = false;
  try{ muted = localStorage.getItem('ot_mute') === '1'; }catch(e){}
  function ensure(){
    if(muted) return null;
    try{
      if(!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
      if(ctx.state === 'suspended') ctx.resume();
      return ctx;
    }catch(e){ return null; }
  }
  function tone(freq, dur, type, vol, delay){
    var c = ensure(); if(!c) return;
    var t0 = c.currentTime + (delay || 0);
    var o = c.createOscillator(), g = c.createGain();
    o.type = type || 'sine';
    o.frequency.setValueAtTime(freq, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol || 0.1, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(c.destination);
    o.start(t0); o.stop(t0 + dur + 0.02);
  }
  function noise(dur, vol, freq, q){
    var c = ensure(); if(!c) return;
    var t0 = c.currentTime;
    var len = Math.floor(c.sampleRate * dur);
    var buf = c.createBuffer(1, len, c.sampleRate);
    var d = buf.getChannelData(0);
    for(var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
    var s = c.createBufferSource(); s.buffer = buf;
    var f = c.createBiquadFilter(); f.type = 'bandpass';
    f.frequency.value = freq || 1200; f.Q.value = q || 1;
    var g = c.createGain(); g.gain.value = vol || 0.1;
    s.connect(f); f.connect(g); g.connect(c.destination);
    s.start(t0);
  }
  return {
    unlock: function(){ ensure(); },
    lift: function(){ noise(0.02, 0.07, 2600, 2); },
    drop: function(){ noise(0.05, 0.15, 1800, 1.2); tone(1180, 0.05, 'triangle', 0.07, 0.01); },
    cash: function(){ tone(880, 0.05, 'triangle', 0.09); tone(1320, 0.06, 'triangle', 0.09, 0.055); },
    pay: function(){ tone(330, 0.07, 'sine', 0.11); tone(247, 0.08, 'sine', 0.09, 0.06); },
    stamp: function(){ tone(96, 0.13, 'sine', 0.2); noise(0.1, 0.16, 420, 0.8); },
    fail: function(){ tone(196, 0.16, 'sawtooth', 0.06); tone(147, 0.2, 'sawtooth', 0.05, 0.12); },
    isMuted: function(){ return muted; },
    toggle: function(){ muted = !muted; try{ localStorage.setItem('ot_mute', muted ? '1' : '0'); }catch(e){} return muted; }
  };
})();
document.addEventListener('pointerdown', function(){
  if(!window.__sfxUnlocked){ window.__sfxUnlocked = 1; SFX.unlock(); }
});
function sealFx(){
  SFX.stamp(); vib(25);
  var fl = document.getElementById('sealflash');
  if(fl){ fl.style.opacity = '1'; setTimeout(function(){ fl.style.opacity = '0'; }, 160); }
}""")

# ========== 3) 音效挂载点 ==========
rep("function pay(n, t, e, silent){ S.cash -= n; S.ledger.push({a:-n, t:t, e:e}); if(!silent) toastCash(-n); }",
    "function pay(n, t, e, silent){ S.cash -= n; S.ledger.push({a:-n, t:t, e:e}); if(!silent){ toastCash(-n); SFX.pay(); } }")
rep("function gain(n, t, e){ S.cash += n; S.ledger.push({a:n, t:t, e:e}); toastCash(+n); }",
    "function gain(n, t, e){ S.cash += n; S.ledger.push({a:n, t:t, e:e}); toastCash(+n); SFX.cash(); }")

# 落盘音效+震动（serve 成功分支内）
rep("    var name = card.querySelector('b').textContent;",
"""    SFX.drop(); vib(15);
    var name = card.querySelector('b').textContent;""")

# 投诉音效+震动
rep("          mgMsg(t+' 号桌等急了，投诉！口碑 −1');",
"""          mgMsg(t+' 号桌等急了，投诉！口碑 −1');
          SFX.fail(); vib([30, 40, 30]);""")

# 拿起盘子音效
rep("""    startX=e.clientX; startY=e.clientY; moved=false;
    card.classList.add('lift');""",
"""    startX=e.clientX; startY=e.clientY; moved=false;
    card.classList.add('lift');
    SFX.lift();""")

# 盖章演出：s04a（债主盖清讫章）
rep("  s04a:{img:1, next:'s04x', lines:[",
    "  s04a:{img:1, next:'s04x', onEnter:function(){ sealFx(); }, lines:[")

# ========== 4) 现金滚动（syncHud 内替换直读） ==========
rep("  document.getElementById('hCash').textContent = fmt(S.cash);",
    "  setCashDisplay(S.cash);")
rep("function syncHud(){",
"""var _cashPrev = null;
function setCashDisplay(v){
  var el = document.getElementById('hCash');
  if(!el) return;
  if(_cashPrev === null || _cashPrev === v){ _cashPrev = v; el.textContent = fmt(v); return; }
  var from = _cashPrev, to = v; _cashPrev = v;
  var t0 = performance.now();
  (function step(t){
    var k = Math.min(1, (t - t0) / 200);
    var e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    el.textContent = fmt(Math.round(from + (to - from) * e));
    if(k < 1) requestAnimationFrame(step); else el.textContent = fmt(to);
  })(performance.now());
}

function syncHud(){""")

# ========== 5) 转席单底栏特写 ==========
rep("function render(){\n  var nd = NODES[S.node];",
"""function showSlip(){
  var box = document.getElementById('slipbox');
  if(!box) return;
  box.innerHTML = '<div class="slip"><div class="slip-h">转 席 单</div>'+
    '<div class="slip-row"><span>寿宴 · 十二桌</span><span>福满楼</span></div>'+
    '<div class="slip-row"><span>承办</span><span>对门酒楼</span></div>'+
    '<div class="slip-foot" id="slipFoot"><div class="slip-amt">介绍费 80 元/桌 × 12 桌 = <b>960 元</b></div><div class="slip-thumb"></div></div>'+
    '<div class="slip-row" style="margin:7px 0 0;font-size:10px;color:#9A8A6A">经手人签字：　　</div></div>';
  box.classList.add('on');
  setTimeout(function(){
    var f = document.getElementById('slipFoot');
    if(f){ f.classList.add('rev'); SFX.lift(); }
  }, 900);
}
function hideSlip(){
  var box = document.getElementById('slipbox');
  if(box){ box.classList.remove('on'); box.innerHTML = ''; }
}

function render(){
  hideSlip();
  var nd = NODES[S.node];""")

rep("  s29:{img:6, lines:[",
    "  s29:{img:6, onEnter:function(){ showSlip(); }, lines:[")

# ========== 6) 静音按钮 + 纸面/闪光 DOM ==========
rep("""    <button class="tbtn" id="hudMap" type="button">剧情图鉴 <span id="hMap">0/3</span></button>
  </div>""",
"""    <button class="tbtn" id="hudMap" type="button">剧情图鉴 <span id="hMap">0/3</span></button>
    <button class="tbtn" id="hudMute" type="button" title="音效开关">🔊</button>
  </div>""")

rep('  <div id="delta"></div>',
'''  <div id="delta"></div>
  <div id="slipbox"></div>
  <div id="sealflash"></div>''')

# ========== 7) CSS ==========
rep(".mg-tray{",
"""#slipbox{position:fixed;left:0;right:0;top:96px;display:none;justify-content:center;z-index:70;pointer-events:none;}
#slipbox.on{display:flex;}
.slip{width:252px;background:#FBF6EA;border:1.5px solid #C9B37E;border-radius:6px;box-shadow:0 10px 26px rgba(60,40,20,.22);padding:10px 12px 12px;transform:translateY(-6px) rotate(-1.2deg);opacity:0;transition:opacity .28s,transform .28s;}
#slipbox.on .slip{opacity:1;transform:translateY(0) rotate(-1.2deg);}
.slip-h{font-size:13px;font-weight:800;letter-spacing:3px;text-align:center;border-bottom:1px dashed #C9B37E;padding-bottom:6px;margin-bottom:8px;}
.slip-row{display:flex;justify-content:space-between;font-size:11px;color:#6B5B3E;margin-bottom:5px;}
.slip-foot{position:relative;overflow:hidden;margin-top:6px;border-top:1px dashed #C9B37E;padding-top:6px;min-height:20px;}
.slip-amt{font-size:12.5px;font-weight:800;color:#B4552D;opacity:0;transition:opacity .25s;}
.slip-amt b{font-size:14px;}
.slip-foot.rev .slip-amt{opacity:1;}
.slip-thumb{position:absolute;left:-2px;right:-2px;top:0;bottom:0;background:#3E3A33;border-radius:3px;transition:transform .2s;opacity:.92;}
.slip-foot.rev .slip-thumb{transform:translateX(calc(100% + 8px));}
#sealflash{position:fixed;inset:0;background:radial-gradient(circle at 50% 44%, rgba(180,60,40,.20), transparent 55%);opacity:0;pointer-events:none;transition:opacity .12s;z-index:80;}
.mg-tray{""")

# 去掉重复注入的 .dish.done（第 5 处原样在别处已有，避免双份）
if src.count(".dish.done{opacity:.38") > 1:
    src = src.replace(".dish.done{opacity:.38;transform:scale(.94);pointer-events:none;}\n.mg-tray{",
                      ".mg-tray{", 1)

open(path, "w", encoding="utf-8").write(src)
print("V14 PATCHED spots:", n[0])
