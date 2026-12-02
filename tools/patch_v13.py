# -*- coding: utf-8 -*-
# v0.13: 剧情树抽成独立组件 + 美化；耐心钟仅随已出锅批次走
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()

def rep(old, new):
    global src
    if old not in src: print("!!MISS:", old[:70].replace("\n"," ")); return
    src = src.replace(old, new, 1)

# ---------- 1) 耐心钟只对已出锅批次计时 ----------
rep("""    /* 耐心衰减 */
    Object.keys(g.pats).forEach(function(t){
      g.pats[t] -= 1;""",
"""    /* 耐心衰减：只对已经出锅的批次计时 */
    Object.keys(g.pats).forEach(function(t){
      var halfN = Math.ceil(g.def.dishes.length / 2);
      var di = -1;
      g.def.dishes.forEach(function(d, i2){ if (d[1] === +t) di = i2; });
      var tableBatch = di < halfN ? 1 : 2;
      if(tableBatch > g.batch) return;
      g.pats[t] -= 1;""")

# ---------- 2) 树组件（独立 CSS + 渲染函数），替换 renderMap 内部实现 ----------
start_marker = "/* ---------- 剧情图鉴（纵向决策树） ---------- */"
end_marker = "function closeMap(){"
start = src.index(start_marker)
end = src.index(end_marker)

component = """/* ============================================================
   剧情图鉴组件（独立模块）OtTree
   用法：OtTree.mount(containerEl, {history, tree, ach, routes, onJump, onNote})
   ============================================================ */
var OtTree = (function(){
  var CSS_ID = 'otTreeCss';
  var CSS = [
    '.ott-root{position:relative;width:100%;max-width:358px;margin:0 auto;padding:2px 0 4px;',
    '  background-image:radial-gradient(rgba(201,161,90,.10) 1px, transparent 1px);',
    '  background-size:14px 14px;}',
    '.ott-canvas{position:relative;width:100%;}',
    '.ott-svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible;}',
    '.ott-node{position:absolute;transform:translate(-50%,0);z-index:2;border-radius:12px;',
    '  border:1.5px solid #2A2620;background:var(--card);padding:5px 12px;font-size:12.5px;',
    '  font-weight:800;letter-spacing:1px;white-space:nowrap;box-shadow:0 2px 0 rgba(42,38,32,.08);',
    '  opacity:0;animation:ottIn .35s ease forwards;}',
    '.ott-node.start{background:var(--ink);color:#FFF8EE;border-color:var(--ink);font-size:13px;}',
    '.ott-node.dec{background:linear-gradient(180deg,#FBF5E6,#F3EAD6);}',
    '.ott-node.dec .ott-stamp{display:block;font-size:9px;letter-spacing:2px;color:#B49B6C;font-weight:600;margin-bottom:-1px;}',
    '.ott-node.end{border-style:dashed;color:var(--muted);font-size:11.5px;border-radius:999px;font-weight:700;}',
    '.ott-node.end.lit{border-style:solid;border-color:#B4552D;color:#B4552D;background:#FBEDE6;}',
    '.ott-merge{position:absolute;width:7px;height:7px;border-radius:50%;background:#D8CFC0;',
    '  transform:translate(-50%,-50%);z-index:1;}',
    '.ott-chip{position:absolute;transform:translate(-50%,0);z-index:2;display:flex;align-items:center;gap:4px;',
    '  border:1.5px solid #E0D6C2;border-radius:999px;background:var(--card);padding:3px 8px;',
    '  font-size:11px;line-height:1.25;cursor:pointer;white-space:nowrap;max-width:120px;overflow:hidden;',
    '  opacity:0;animation:ottIn .35s ease forwards;transition:transform .15s, box-shadow .15s;}',
    '.ott-chip:active{transform:translate(-50%,1px) scale(.98);}',
    '.ott-chip .seal{width:15px;height:15px;border-radius:50%;border:1px solid #D8C9A8;background:var(--paper);',
    '  font-size:9px;display:flex;align-items:center;justify-content:center;flex:0 0 15px;color:#8A7A6A;font-weight:800;}',
    '.ott-chip.tried{border-color:#C9A15A;}',
    '.ott-chip.tried .seal{background:#C9A15A;border-color:#C9A15A;color:#fff;}',
    '.ott-chip.on{border-color:#B4552D;background:#FBEDE6;font-weight:700;box-shadow:0 0 0 3px rgba(180,85,45,.12);}',
    '.ott-chip.on .seal{background:#B4552D;border-color:#B4552D;color:#fff;}',
    '.ott-chip.unvisited{opacity:.55;border-style:dashed;}',
    '.ott-tag{font-size:9px;margin-left:2px;}',
    '.ott-progress{display:flex;align-items:center;gap:5px;font-size:10.5px;color:var(--muted);margin:2px 0 6px;}',
    '.ott-dots{display:flex;gap:3px;}',
    '.ott-dot{width:9px;height:9px;border-radius:50%;border:1px solid #D8C9A8;background:#fff;}',
    '.ott-dot.lit{background:#C9A15A;border-color:#C9A15A;}',
    '.ott-stars{display:flex;gap:4px;font-size:12px;line-height:1;}',
    '.ott-star{color:#D8C9A8;}',
    '.ott-star.lit{color:#B4552D;}',
    '.ott-legend{font-size:10px;color:var(--muted);text-align:center;margin-top:6px;line-height:1.7;}',
    '@keyframes ottIn{from{opacity:0;transform:translate(-50%,8px);}to{opacity:1;transform:translate(-50%,0);}}'
  ].join('');

  var LAYOUT = {
    w: 358, h: 620,
    start:{x:179, y:10, label:'今晚开店'},
    d1:{x:179, y:62, stamp:'决定一', title:'冷柜逼债'},
    b1a:{x:118, y:110}, b1b:{x:240, y:110},
    m1:{x:179, y:156},
    d2:{x:179, y:200, stamp:'决定二', title:'席位风波'},
    b2a:{x:56, y:246}, b2b:{x:179, y:246}, b2c:{x:300, y:246},
    m2:{x:179, y:292},
    d3:{x:179, y:336, stamp:'决定三', title:'欠薪难题'},
    b3a:{x:118, y:384}, b3b:{x:240, y:384},
    m3:{x:179, y:430},
    fail:{x:52, y:336, label:'上菜崩了'},
    e1:{x:64, y:530, label:'没撑住'},
    e2:{x:179, y:530, label:'今晚不关门'},
    e3:{x:296, y:530, label:'合作愉快'}
  };
  var OPT_LABELS = {
    s03:{a:'付八百', b:'签欠条'},
    s09:{a:'补货', b:'换菜', c:'转席'},
    s14:{a:'结薪', b:'退款'}
  };

  function mount(el, opts){
    opts = opts || {};
    if(!document.getElementById(CSS_ID)){
      var st = document.createElement('style');
      st.id = CSS_ID; st.textContent = CSS;
      document.head.appendChild(st);
    }
    var H = opts.history || [];
    var tr = opts.tree || {};
    var ach = opts.ach || [];
    var routes = opts.routes || [];
    var T = LAYOUT;
    var endLit = {e1: ach.indexOf('hold')>=0, e2: ach.indexOf('open_tonight')>=0, e3: ach.indexOf('deal')>=0};

    function entOf(node){ var e=null; for(var i=0;i<H.length;i++){ if(H[i].node===node) e=H[i]; } return e; }
    function stateOf(node,k){
      var ent = entOf(node);
      var picked = ent && ent.picked===k;
      var ever = !!(tr[node] && tr[node][k]);
      return picked ? 'on' : (ever ? 'tried' : 'unvisited');
    }

    var html = '<div class="ott-root"><div class="ott-canvas" style="height:'+T.h+'px">';
    html += '<svg class="ott-svg" viewBox="0 0 '+T.w+' '+T.h+'" preserveAspectRatio="none"></svg>';
    html += '<div class="ott-node start" style="left:'+T.start.x+'px;top:'+T.start.y+'px;animation-delay:.02s">'+T.start.label+'</div>';
    ['d1','d2','d3'].forEach(function(dn, i){
      html += '<div class="ott-node dec" style="left:'+T[dn].x+'px;top:'+T[dn].y+'px;animation-delay:'+(0.06*i+0.06)+'s">'+
        '<span class="ott-stamp">'+T[dn].stamp+'</span>'+T[dn].title+'</div>';
    });
    ['m1','m2','m3'].forEach(function(m){
      html += '<div class="ott-merge" style="left:'+T[m].x+'px;top:'+T[m].y+'px;"></div>';
    });
    html += '<div class="ott-node end" style="left:'+T.fail.x+'px;top:'+T.fail.y+'px;animation-delay:.2s;cursor:default">上菜崩了</div>';

    var chipDefs = [
      ['b1a','s03','a',T.b1a],['b1b','s03','b',T.b1b],
      ['b2a','s09','a',T.b2a],['b2b','s09','b',T.b2b],['b2c','s09','c',T.b2c],
      ['b3a','s14','a',T.b3a],['b3b','s14','b',T.b3b]
    ];
    chipDefs.forEach(function(cd, i){
      var node=cd[1], k=cd[2], pos=cd[3];
      var st = stateOf(node,k);
      var tag = st==='on' ? '<span class="ott-tag" style="color:#B4552D">本局</span>'
        : (st==='tried' ? '<span class="ott-tag" style="color:#C9A15A">✓</span>' : '');
      html += '<div class="ott-chip '+st+'" data-node="'+node+'" data-k="'+k+
        '" style="left:'+pos.x+'px;top:'+pos.y+'px;animation-delay:'+(0.05*i+0.12)+'s">'+
        '<span class="seal">'+('ABC'['abc'.indexOf(k)])+'</span>'+OPT_LABELS[node][k]+tag+'</div>';
    });
    [['e1',T.e1],['e2',T.e2],['e3',T.e3]].forEach(function(ep){
      var lit = endLit[ep[0]];
      html += '<div class="ott-node end'+(lit?' lit':'')+'" data-end="'+ep[0]+'" style="left:'+ep[1].x+'px;top:'+ep[1].y+'px;animation-delay:.3s">'+
        (lit?'★ ':'')+ep[1].label+'</div>';
    });
    html += '</div>';

    /* 进度行 */
    var litCount = 0;
    ['open_tonight','deal','hold'].forEach(function(id){ if(ach.indexOf(id)>=0) litCount++; });
    html += '<div class="ott-progress"><span>路线</span><div class="ott-dots">';
    for(var r=0;r<8;r++){ html += '<span class="ott-dot'+(r<routes.length?' lit':'')+'"></span>'; }
    html += '</div><span>'+routes.length+'/8</span><span style="margin-left:10px;">结局</span><div class="ott-stars">';
    ['open_tonight','deal','hold'].forEach(function(id, i2){
      html += '<span class="ott-star'+(ach.indexOf(id)>=0?' lit':'')+'">'+(i2===2?'✕':'★')+'</span>';
    });
    html += '</div><span>'+litCount+'/3</span></div>';
    html += '<div class="ott-legend">金色 = 走过的路　红色 = 本局选择　灰虚线 = 还没走过<br>点分支回到该决定重选；三个结局都点亮，这店就真的摸透了</div></div>';

    el.innerHTML = html;

    /* 连线 */
    var svg = el.querySelector('.ott-svg');
    var NS = 'http://www.w3.org/2000/svg';
    function path(x1,y1,x2,y2,stroke,w,dash,underlay){
      var mx=(x1+x2)/2;
      var d='M '+x1+' '+y1+' C '+mx+' '+(y1+16)+', '+mx+' '+(y2-16)+', '+x2+' '+y2;
      if(underlay){
        var u=document.createElementNS(NS,'path');
        u.setAttribute('d',d); u.setAttribute('fill','none');
        u.setAttribute('stroke','rgba(201,161,90,.18)'); u.setAttribute('stroke-width',6);
        u.setAttribute('stroke-linecap','round');
        svg.appendChild(u);
      }
      var p=document.createElementNS(NS,'path');
      p.setAttribute('d',d); p.setAttribute('fill','none');
      p.setAttribute('stroke',stroke); p.setAttribute('stroke-width',w);
      p.setAttribute('stroke-linecap','round');
      if(dash) p.setAttribute('stroke-dasharray',dash);
      svg.appendChild(p);
    }
    var NEU='#D8CFC0', GOLD='#C9A15A', RED='#B4552D';
    function sc(node,k){
      var st=stateOf(node,k);
      if(st==='on') return {c:RED,w:2.6,under:true};
      if(st==='tried') return {c:GOLD,w:2,under:true};
      return {c:'#CBBFA8',w:1.3,d:'3 3'};
    }
    path(T.start.x,T.start.y+26,T.d1.x,T.d1.y,NEU,1.6);
    [['b1a','a','s03'],['b1b','b','s03']].forEach(function(bc){
      var p2=sc(bc[2],bc[1]); path(T.d1.x,T.d1.y+36,T[bc[0]].x,T[bc[0]].y,p2.c,p2.w,p2.d,p2.under);
      path(T[bc[0]].x,T[bc[0]].y+26,T.m1.x,T.m1.y,NEU,1.2);
    });
    path(T.m1.x,T.m1.y,T.d2.x,T.d2.y,NEU,1.6);
    [['b2a','a'],['b2b','b'],['b2c','c']].forEach(function(bc){
      var p2=sc('s09',bc[1]); path(T.d2.x,T.d2.y+36,T[bc[0]].x,T[bc[0]].y,p2.c,p2.w,p2.d,p2.under);
    });
    [['b2a'],['b2b']].forEach(function(bc){ path(T[bc[0]].x,T[bc[0]].y+26,T.m2.x,T.m2.y,NEU,1.2); });
    path(T.m2.x,T.m2.y,T.d3.x,T.d3.y,NEU,1.6);
    [['b3a','a'],['b3b','b']].forEach(function(bc){
      var p2=sc('s14',bc[1]); path(T.d3.x,T.d3.y+36,T[bc[0]].x,T[bc[0]].y,p2.c,p2.w,p2.d,p2.under);
      path(T[bc[0]].x,T[bc[0]].y+26,T.m3.x,T.m3.y,NEU,1.2);
    });
    path(T.m3.x,T.m3.y,T.e2.x,T.e2.y,NEU,1.6);
    path(T.b2c.x,T.b2c.y+26,T.e3.x,T.e3.y,'#D8CFC0',1.2,'4 4');
    path(T.fail.x,T.fail.y+26,T.e1.x,T.e1.y,'#D8CFC0',1.2,'4 4');

    el.querySelectorAll('.ott-chip').forEach(function(ch){
      ch.onclick = function(){
        var node=ch.dataset.node, k=ch.dataset.k;
        if(opts.onTap) opts.onTap(node,k,entOf(node));
      };
    });
    el.querySelectorAll('.ott-node.end').forEach(function(en){
      en.onclick = function(){ if(opts.onNote) opts.onNote(en.dataset.end, endLit[en.dataset.end]); };
    });
  }

  return { mount: mount };
})();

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

  sheet.innerHTML = '<div class="sheet-head"><span class="sheet-title">剧情图鉴</span>'+
    '<button class="sheet-close" id="mapClose" type="button">✕</button></div>'+
    '<div class="tree-wrap" id="treeWrap"></div>';
  OtTree.mount(sheet.querySelector('#treeWrap'), {
    history: H, tree: tr, ach: ach, routes: unlocked,
    onTap: function(node, k, ent){
      if(!ent){ mgToastMap('本局没走到这个决定'); return; }
      askJump(node, ent);
    },
    onNote: function(id, lit){
      if(lit){ mgToastMap('★ 这个结局拿到过了'); }
      else { mgToastMap('还没解锁这个结局'); }
    }
  });
  sheet.querySelector('#mapClose').onclick = closeMap;
  ov.onclick = function(e){ if(e.target === ov){ closeMap(); } };
  syncHud();
}

"""
src = src[:start] + component + src[end:]
open(path, "w", encoding="utf-8").write(src)
print("TREE COMPONENT WROTE")
