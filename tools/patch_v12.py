# -*- coding: utf-8 -*-
# v0.12: 固定工具条(记录/图鉴) + 纵向决策树(分叉汇合三结局)
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
orig = src

def rep(old, new):
    global src
    if old not in src:
        print("!! MISS:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new, 1)

# ---------- 1) HUD 回归三格 + 新工具条 ----------
rep("""  <div id="hud" style="display:none">
    <div class="cell"><span class="k">现金</span><span class="v cash" id="hCash">3,000</span></div>
    <div class="cell"><span class="k">口碑</span><span class="v" id="hRep">没人看好</span></div>
    <div class="cell"><span class="k">人手</span><span class="v" id="hStaff">2</span></div>
    <button class="cell mapcell" id="hudMap" type="button"><span class="k">剧情线</span><span class="v" id="hMap">0/3</span></button>
  </div>""",
"""  <div id="hud" style="display:none">
    <div class="cell"><span class="k">现金</span><span class="v cash" id="hCash">3,000</span></div>
    <div class="cell"><span class="k">口碑</span><span class="v" id="hRep">没人看好</span></div>
    <div class="cell"><span class="k">人手</span><span class="v" id="hStaff">2</span></div>
  </div>
  <div id="toolbar" style="display:none">
    <button class="tbtn" id="logBtn" type="button">记录</button>
    <button class="tbtn" id="hudMap" type="button">剧情图鉴 <span id="hMap">0/3</span></button>
  </div>""")

rep("""  <div id="delta"></div>
  <button id="logBtn" type="button">记录</button>""",
"""  <div id="delta"></div>""")

# ---------- 2) CSS：工具条 + 树节点 ----------
rep("""#logBtn{position:fixed;left:12px;bottom:calc(env(safe-area-inset-bottom) + 96px);z-index:5;
  font-size:11px;color:var(--muted);background:rgba(250,247,240,.92);border:1px solid var(--line);
  border-radius:999px;padding:4px 12px;font-family:inherit;box-shadow:0 1px 3px rgba(42,38,32,.08);}""",
"""#toolbar{display:flex;gap:8px;padding:6px 16px 7px;border-bottom:1px dashed var(--line);flex:0 0 auto;background:var(--bg);}
#toolbar .tbtn{font-size:12px;color:var(--muted);background:var(--card);border:1px solid var(--line);
  border-radius:999px;padding:3px 12px;font-family:inherit;cursor:pointer;}
#toolbar .tbtn:active{transform:translateY(1px);}
#toolbar #hMap{color:var(--accent);font-weight:700;}""")

rep("""#hud .cell{min-width:0;flex:1;}
#hudMap{background:transparent;border:none;font-family:inherit;cursor:pointer;padding:2px 4px;align-items:center;}
#hudMap:active{opacity:.6;}
#hudMap .v{color:var(--accent);}
#hudMap .v.saved{animation:savedflash 1.1s ease;}
@keyframes savedflash{0%{color:#5A7D5A;opacity:1;}100%{color:var(--accent);opacity:1;}}""",
"""#hud .cell{min-width:0;flex:1;}""")

# 保存闪随 hudMap 移除，改为工具条数值闪
rep("""var _lastTick = 0;
function saveTick(){
  var now = Date.now();
  if(now - _lastTick < 2500) return;
  _lastTick = now;
  var el = document.getElementById('hMap');
  if(!el) return;
  el.classList.remove('saved');
  void el.offsetWidth;
  el.classList.add('saved');
}""",
"""var _lastTick = 0;
function saveTick(){
  var now = Date.now();
  if(now - _lastTick < 2500) return;
  _lastTick = now;
  var el = document.getElementById('hMap');
  if(!el) return;
  el.style.color = '#5A7D5A';
  setTimeout(function(){ el.style.color = ''; }, 900);
}""")

# hud 显隐时工具条同步
rep("""  hud.style.display = nd.cover ? 'none' : 'flex';""",
"""  hud.style.display = nd.cover ? 'none' : 'flex';
  var tb = document.getElementById('toolbar');
  if(tb) tb.style.display = nd.cover ? 'none' : 'flex';""")

# syncHud 文案：0/3 → n/3
rep("""  var n = (S.history || []).length;
  var waiting = NODES[S.node] && NODES[S.node].choice ? 1 : 0;
  document.getElementById('hMap').textContent = n + '/3' + (waiting ? ' ·待选' : '');""",
"""  var n = (S.history || []).length;
  var waiting = NODES[S.node] && NODES[S.node].choice ? 1 : 0;
  document.getElementById('hMap').textContent = n + '/3' + (waiting ? ' ·待选' : '');""")

# ---------- 3) 新树 CSS ----------
rep(""".tchip{position:absolute;left:92px;right:4px;border:1.5px solid var(--line);border-radius:999px;
  background:var(--card);padding:5px 12px;font-size:13px;line-height:1.3;cursor:pointer;
  display:flex;align-items:center;gap:8px;opacity:0;animation:tnodeIn .4s ease forwards;z-index:2;}""",
""".tchip{position:absolute;border:1.5px solid var(--line);border-radius:999px;
  background:var(--card);padding:4px 8px;font-size:11.5px;line-height:1.2;cursor:pointer;
  display:flex;align-items:center;gap:4px;opacity:0;animation:tnodeIn .4s ease forwards;z-index:2;
  white-space:nowrap;transform:translate(-50%,0);}
.tnodex{position:absolute;transform:translate(-50%,0);border:1.5px solid var(--ink);border-radius:10px;
  background:var(--card);padding:4px 10px;font-size:12px;font-weight:800;line-height:1.2;
  white-space:nowrap;z-index:2;opacity:0;animation:tnodeIn .4s ease forwards;}
.tnodex.dec{background:var(--paper);}
.tnodex.end.lit{border-color:#B4552D;color:#B4552D;}
.tnodex.end{color:var(--muted);border-style:dashed;font-size:11.5px;}
.tmerge{position:absolute;width:8px;height:8px;border-radius:50%;background:#D8CFC0;transform:translate(-50%,-50%);z-index:1;}
.tsvg .edge{fill:none;stroke-linecap:round;}""")

# ---------- 4) renderMap 整体替换为纵向树 ----------
start_marker = "/* ---------- 剧情线（可视分支树） ---------- */"
end_marker = "function showDealConfirm("
start = src.index(start_marker)
end = src.index(end_marker)

new_fn = """/* ---------- 剧情图鉴（纵向决策树） ---------- */
var DEC_META = [
  {node:'s03', title:'冷柜逼债', who:'债主', img:1, opts:{a:'付八百', b:'签欠条'}},
  {node:'s09', title:'席位风波', who:'刘顺', img:2, opts:{a:'补货', b:'换菜', c:'转席'}},
  {node:'s14', title:'欠薪难题', who:'陈姐', img:4, opts:{a:'结薪', b:'退款'}}
];

/* 树坐标（容器 366 宽） */
var TREE = {
  w: 366, h: 610,
  start:{x:183, y:18, label:'今晚开店'},
  d1:{x:183, y:66, title:'冷柜逼债', stamp:'决定一'},
  b1a:{x:118, y:116}, b1b:{x:248, y:116},
  m1:{x:183, y:162},
  d2:{x:183, y:208, title:'席位风波', stamp:'决定二'},
  b2a:{x:52, y:258}, b2b:{x:183, y:258}, b2c:{x:314, y:258},
  m2:{x:183, y:304},
  d3:{x:183, y:350, title:'欠薪难题', stamp:'决定三'},
  b3a:{x:118, y:400}, b3b:{x:248, y:400},
  m3:{x:183, y:446},
  fail:{x:52, y:350, label:'上菜崩了'},
  e1:{x:52, y:540, label:'这一晚没撑住'},
  e2:{x:183, y:540, label:'今晚不关门'},
  e3:{x:314, y:540, label:'合作愉快'}
};

function renderMap(){
  var ov = document.getElementById('map');
  var sheet = document.getElementById('mapSheet');
  ov.style.display='block';
  requestAnimationFrame(function(){ sheet.classList.add('open'); });

  var H = S.history || [];
  var unlocked = [];
  try{ unlocked = JSON.parse(localStorage.getItem('ot_routes')||'[]'); }catch(e){}
  var ach = [];
  try{ ach = JSON.parse(localStorage.getItem('ot_ach')||'[]'); }catch(e){}
  var tr = {};
  try{ tr = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}

  var T = TREE;
  var html = '<div class="tree" style="width:'+T.w+'px;height:'+T.h+'px">';
  html += '<svg class="tsvg" viewBox="0 0 '+T.w+' '+T.h+'" width="'+T.w+'" height="'+T.h+'"></svg>';

  /* 结局点亮状态 */
  var endLit = {e1: ach.indexOf('hold')>=0, e2: ach.indexOf('open_tonight')>=0, e3: ach.indexOf('deal')>=0};
  /* 分支状态 */
  function chipCls(node, k){
    var ent = null;
    for(var i=0;i<H.length;i++){ if(H[i].node===node){ ent = H[i]; } }
    var picked = ent && ent.picked===k;
    var ever = !!(tr[node] && tr[node][k]);
    return {cls: picked ? ' on' : (ever ? ' tried' : ' unvisited'), tag:
      picked ? '<span style="font-size:9.5px;color:#6B8B52;">●本局</span>' :
      (ever ? '<span style="font-size:9.5px;color:#C9A15A;">✓</span>' : '<span style="font-size:9.5px;color:#C8BEB0;">·</span>')};
  }

  /* 节点 */
  function nodeHtml(pos, label, cls, extra){
    return '<div class="'+cls+'" style="left:'+pos.x+'px;top:'+pos.y+'px;'+(extra||'')+'">'+label+'</div>';
  }
  html += nodeHtml(T.start, '今晚开店', 'tnode');
  html += '<div class="tnodex dec" style="left:'+T.d1.x+'px;top:'+T.d1.y+'px;animation-delay:.05s">冷柜逼债</div>';
  html += '<div class="tnodex dec" style="left:'+T.d2.x+'px;top:'+T.d2.y+'px;animation-delay:.1s">席位风波</div>';
  html += '<div class="tnodex dec" style="left:'+T.d3.x+'px;top:'+T.d3.y+'px;animation-delay:.15s">欠薪难题</div>';
  ['m1','m2','m3'].forEach(function(m){ html += '<div class="tmerge" style="left:'+T[m].x+'px;top:'+T[m].y+'px;"></div>'; });
  html += '<div class="tnodex end" style="left:'+T.fail.x+'px;top:'+T.fail.y+'px;animation-delay:.2s;cursor:default;">上菜崩了</div>';

  var chipDefs = [
    ['b1a','s03','a',T.b1a],['b1b','s03','b',T.b1b],
    ['b2a','s09','a',T.b2a],['b2b','s09','b',T.b2b],['b2c','s09','c',T.b2c],
    ['b3a','s14','a',T.b3a],['b3b','s14','b',T.b3b]
  ];
  chipDefs.forEach(function(cd, i){
    var node = cd[1], k = cd[2], pos = cd[3];
    var st = chipCls(node, k);
    var idx = ['a','b','c'].indexOf(k);
    html += '<div class="tchip'+st.cls+'" data-node="'+node+'" data-k="'+k+
      '" style="left:'+pos.x+'px;top:'+pos.y+'px;animation-delay:'+(0.06*i+0.1)+'s">'+
      '<b style="width:15px;height:15px;border-radius:50%;background:var(--paper);border:1px solid #D8C9A8;font-size:9px;display:flex;align-items:center;justify-content:center;">'+
      ('ABC'[idx])+'</b>'+DEC_META.filter(function(d){return d.node===node;})[0].opts[k]+st.tag+'</div>';
  });

  /* 结局三枚 */
  [['e1',T.e1],['e2',T.e2],['e3',T.e3]].forEach(function(ep){
    var lit = endLit[ep[0]];
    html += '<div class="tnodex end'+(lit?' lit':'')+'" data-end="'+ep[0]+'" style="left:'+ep[1].x+'px;top:'+ep[1].y+'px;animation-delay:.3s;transform:translate(-50%,0)">'+
      (lit ? '★ ' : '')+ep[1].label+'</div>';
  });
  html += '</div>';

  var ts = treeStats();
  var endCount = 0;
  ['open_tonight','deal','hold'].forEach(function(id){ if(ach.indexOf(id)>=0){ endCount += 1; } });
  sheet.innerHTML = '<div class="sheet-head"><span class="sheet-title">剧情图鉴</span>'+
    '<button class="sheet-close" id="mapClose" type="button">✕</button></div>'+
    '<div class="sheet-sub">路线 '+unlocked.length+'/8 · 结局 '+endCount+'/3 · 分支已试 '+ts.tried+'/'+ts.total+'</div>'+
    '<div class="tree-wrap" id="treeWrap">'+html+'</div>';

  /* SVG 连线 */
  var svg = sheet.querySelector('.tsvg');
  var NS = 'http://www.w3.org/2000/svg';
  function cx(p){ return p.x; }
  function cy(p){ return p.y + 16; }
  function edge(x1,y1,x2,y2,stroke,w,dash){
    var p = document.createElementNS(NS,'path');
    var mx = (x1+x2)/2;
    p.setAttribute('d','M '+x1+' '+y1+' C '+mx+' '+(y1+18)+', '+mx+' '+(y2-18)+', '+x2+' '+y2);
    p.setAttribute('class','edge');
    p.setAttribute('stroke',stroke); p.setAttribute('stroke-width',w);
    if(dash) p.setAttribute('stroke-dasharray',dash);
    svg.appendChild(p);
  }
  var NEU='#D8CFC0';
  function stColor(node,k){
    var st = chipCls(node,k);
    if(st.cls.indexOf(' on')>=0) return {c:'#B4552D',w:2.5};
    if(st.cls.indexOf(' tried')>=0) return {c:'#C9A15A',w:2};
    return {c:NEU,w:1.2,d:'4 4'};
  }
  /* 主干 */
  edge(cx(T.start),cy(T.start)+18,cx(T.d1),T.d1.y,NEU,1.6);
  edge(cx(T.d1),T.d1.y+34,cx(T.b1a),T.b1a.y,stColor('s03','a').c,stColor('s03','a').w,stColor('s03','a').d);
  edge(cx(T.d1),T.d1.y+34,cx(T.b1b),T.b1b.y,stColor('s03','b').c,stColor('s03','b').w,stColor('s03','b').d);
  edge(cx(T.b1a),T.b1a.y+30,cx(T.m1),T.m1.y,NEU,1.2);
  edge(cx(T.b1b),T.b1b.y+30,cx(T.m1),T.m1.y,NEU,1.2);
  edge(cx(T.m1),T.m1.y,cx(T.d2),T.d2.y,NEU,1.6);
  ['a','b','c'].forEach(function(k){
    var pos = k==='a'?T.b2a:(k==='b'?T.b2b:T.b2c);
    var sc = stColor('s09',k);
    edge(cx(T.d2),T.d2.y+34,cx(pos),pos.y,sc.c,sc.w,sc.d);
  });
  edge(cx(T.b2a),T.b2a.y+30,cx(T.m2),T.m2.y,NEU,1.2);
  edge(cx(T.b2b),T.b2b.y+30,cx(T.m2),T.m2.y,NEU,1.2);
  edge(cx(T.m2),T.m2.y,cx(T.d3),T.d3.y,NEU,1.6);
  ['a','b'].forEach(function(k){
    var pos = k==='a'?T.b3a:T.b3b;
    var sc = stColor('s14',k);
    edge(cx(T.d3),T.d3.y+34,cx(pos),pos.y,sc.c,sc.w,sc.d);
  });
  edge(cx(T.b3a),T.b3a.y+30,cx(T.m3),T.m3.y,NEU,1.2);
  edge(cx(T.b3b),T.b3b.y+30,cx(T.m3),T.m3.y,NEU,1.2);
  /* 汇入结局 */
  edge(cx(T.m3),T.m3.y,cx(T.e2),T.e2.y,NEU,1.6);
  edge(cx(T.b2c),T.b2c.y+30,cx(T.e3),T.e3.y,NEU,1.2,'4 4');
  edge(cx(T.fail),T.fail.y+28,cx(T.e1),T.e1.y,NEU,1.2,'4 4');

  /* 交互 */
  sheet.querySelector('#mapClose').onclick = closeMap;
  ov.onclick = function(e){ if(e.target === ov){ closeMap(); } };
  sheet.querySelectorAll('.tchip').forEach(function(el){
    el.onclick = function(){
      var node = el.dataset.node;
      var ent = null;
      for(var i=0;i<(S.history||[]).length;i++){ if(S.history[i].node===node){ ent = S.history[i]; } }
      if(!ent){ mgToastMap('本局没走到这个决定'); return; }
      askJump(node, ent);
    };
  });
  sheet.querySelectorAll('.tnodex.end').forEach(function(el){
    el.onclick = function(){
      var v = el.dataset.end;
      if(v && endLit[v]){ mgToastMap('★ '+el.textContent.replace('★ ','')+' ——之前拿到过'); }
      else if(v){ mgToastMap('还没解锁这个结局'); }
    };
  });
  /* 视口滚到顶部，便于从树根看起 */
  var tw = sheet.querySelector('#treeWrap');
  tw.scrollTop = 0;
  syncHud();
}

"""
src = src[:start] + new_fn + src[end:]

open(path, "w", encoding="utf-8").write(src)
print("V12 WROTE OK")
