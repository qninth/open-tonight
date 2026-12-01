# -*- coding: utf-8 -*-
# v0.8: 用可视分支树替换 renderMap
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()

start_marker = "/* ---------- 剧情线（分支回溯面板） ---------- */"
end_marker = "function mgToastMap("
start = src.index(start_marker)
end = src.index(end_marker)

new_fn = """/* ---------- 剧情线（可视分支树） ---------- */
var DEC_META = [
  {node:'s03', title:'冷柜逼债', who:'债主', img:1, opts:{a:'付八百', b:'签欠条'}},
  {node:'s09', title:'席位风波', who:'刘顺', img:2, opts:{a:'补货', b:'换菜', c:'转席'}},
  {node:'s14', title:'欠薪难题', who:'陈姐', img:4, opts:{a:'结薪', b:'退款'}}
];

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
  var settled = !!S._settled;

  var W = 358;
  var NX = 8, NW = 52, CX = 92, NCX = NX + NW/2;
  var y = 10, idx = 0;
  var nodes = [], chips = [], segs = [];
  function delay(){ idx += 1; return (idx*70)+'ms'; }

  nodes.push({y:y, img:IMG[1], cls:'pass', stamp:'开场', title:'打烊之后', who:'', d:delay()});
  var openY = y;
  y += 64;

  DEC_META.forEach(function(dec, di){
    var ent = null;
    for(var i=0;i<H.length;i++){ if(H[i].node===dec.node){ ent = H[i]; } }
    var isCur = S.node === dec.node;
    var cls = ent ? (isCur ? 'cur' : 'pass') : 'lock';
    nodes.push({y:y, img:AVATARS[dec.who] ? AVATARS[dec.who].img : IMG[dec.img], cls:cls,
      stamp:'决定'+('一二三'[di]), title:(ent||isCur) ? dec.title : '？？？',
      who:dec.who, d:delay(), isDec:true, di:di,
      lockNote: (!ent && !isCur) ? '继续剧情后解锁' : (isCur ? '等待选择' : '')});
    y += 60;
    if(ent || isCur){
      ['a','b','c'].forEach(function(k){
        if(!dec.opts[k]) return;
        var picked = ent && ent.picked===k;
        chips.push({node:dec.node, k:k, label:dec.opts[k], y:y, picked:picked, d:delay()});
        y += 34;
      });
    } else {
      y += 6;
    }
    segs.push({y1:y-2, y2:y+6, status:(ent||isCur)?'pass':'lock'});
    y += 12;
  });

  segs.push({y1:y-6, y2:y+16, status:settled?'pass':'lock'});
  var endingName = ach.indexOf('deal')>=0 ? '合作愉快' : '今晚不关门';
  nodes.push({y:y+20, img:HERO, cls:settled?'pass':'lock', stamp:'结局', title:settled?endingName:'散席结算', who:'', d:delay()});
  var totalH = y+20+82;

  var html = '<div class="tree" style="height:'+totalH+'px">';
  html += '<svg class="tsvg" viewBox="0 0 '+W+' '+totalH+'" preserveAspectRatio="none"></svg>';
  nodes.forEach(function(n){
    html += '<div class="tnode '+n.cls+'" style="top:'+n.y+'px;left:'+NX+'px;animation-delay:'+n.d+'">'+
      '<img src="'+n.img+'" alt=""></div>';
    var whoHtml = n.who && AVATARS[n.who] ? '<span class="tn" style="color:'+AVATARS[n.who].color+'">'+n.who+'</span>' : '';
    var note = n.lockNote ? '<span class="tlk">'+n.lockNote+'</span>' : '';
    html += '<div class="tinfo" style="top:'+(n.y+6)+'px;animation-delay:'+n.d+'">'+
      '<div><span class="stamp">'+n.stamp+'</span><span class="tt">'+n.title+'</span></div>'+
      '<div>'+whoHtml+' '+note+'</div></div>';
  });
  chips.forEach(function(c){
    html += '<div class="tchip'+(c.picked?' on':'')+'" data-node="'+c.node+'" data-k="'+c.k+
      '" style="top:'+c.y+'px;animation-delay:'+c.d+'"><b>'+(c.k==='a'?'A':c.k==='b'?'B':'C')+'</b>'+c.label+
      (c.picked?'<span style="margin-left:auto;font-size:10px;color:#6B8B52;">● 本局</span>':'')+'</div>';
  });
  html += '</div>';
  html += '<div class="tfoot"><div class="tstat">已解锁路线 '+unlocked.length+'/8 · 点分支或头像，回到该决定重选；之后的进度会重来<br>暖色名字 = 自己人　冷色 = 对头</div>'+
    '<div class="tach">'+
    '<span class="'+(ach.indexOf('open_tonight')>=0?'on':'')+'">● 今晚不关门'+(ach.indexOf('open_tonight')>=0?'':'（未解锁）')+'</span>'+
    '<span class="'+(ach.indexOf('deal')>=0?'on':'')+'">● 合作愉快'+(ach.indexOf('deal')>=0?'':'（未解锁）')+'</span>'+
    '</div></div>';
  sheet.innerHTML = '<div class="sheet-head"><span class="sheet-title">今晚的选择</span>'+
    '<button class="sheet-close" id="mapClose" type="button">✕</button></div>'+
    '<div class="sheet-sub">剧情线 · 分支树</div>'+
    '<div class="tree-wrap" id="treeWrap">'+html+'</div>';

  // SVG 连线
  var svg = sheet.querySelector('.tsvg');
  var NS = 'http://www.w3.org/2000/svg';
  var ai = 0;
  function delay2(){ ai += 1; return (280 + ai*110)+'ms'; }
  function mkPath(d, stroke, w, dash, animate){
    var p = document.createElementNS(NS, 'path');
    p.setAttribute('d', d); p.setAttribute('fill', 'none');
    p.setAttribute('stroke', stroke); p.setAttribute('stroke-width', w);
    if(dash) p.setAttribute('stroke-dasharray', dash);
    p.setAttribute('stroke-linecap', 'round');
    svg.appendChild(p);
    if(animate){
      var L = p.getTotalLength();
      p.style.strokeDasharray = L;
      p.style.strokeDashoffset = L;
      p.getBoundingClientRect();
      p.style.transition = 'stroke-dashoffset .7s ease '+delay2();
      p.style.strokeDashoffset = '0';
    }
    return p;
  }
  var nodeYs = [];
  nodes.forEach(function(n){ nodeYs.push(n.y); });
  var prevY = openY + NW;
  segs.forEach(function(sg){
    var passed = sg.status === 'pass';
    mkPath('M '+NCX+' '+prevY+' L '+NCX+' '+sg.y2,
      passed ? '#C9A15A' : '#D8CFC0', passed ? 3 : 1.5, passed ? null : '4 4', passed);
    prevY = sg.y2;
  });
  chips.forEach(function(c){
    var di = 0;
    for(var i=0;i<DEC_META.length;i++){ if(DEC_META[i].node===c.node){ di=i; } }
    var decY = nodeYs[di+1];
    var d = 'M '+NCX+' '+(decY+NW)+' C '+(NCX+30)+' '+(decY+NW+10)+', '+(CX-30)+' '+(c.y+13)+', '+(CX-2)+' '+(c.y+13);
    mkPath(d, c.picked ? '#6B8B52' : '#D8CFC0', c.picked ? 2.5 : 1.5, c.picked ? null : '4 4', c.picked);
  });

  sheet.querySelector('#mapClose').onclick = closeMap;
  ov.onclick = function(e){ if(e.target === ov){ closeMap(); } };
  sheet.querySelectorAll('.tchip').forEach(function(el){
    el.onclick = function(){
      var node = el.dataset.node;
      var ent = null;
      for(var i=0;i<(S.history||[]).length;i++){ if(S.history[i].node===node){ ent = S.history[i]; } }
      if(!ent){ mgToastMap('还没走到这一步'); return; }
      askJump(node, ent);
    };
  });
  sheet.querySelectorAll('.tnode').forEach(function(el, i){
    if(i===0 || i===nodes.length-1) return;
    el.style.cursor = 'pointer';
    el.onclick = function(){
      var dec = DEC_META[i-1];
      var ent = null;
      for(var j=0;j<(S.history||[]).length;j++){ if(S.history[j].node===dec.node){ ent = S.history[j]; } }
      if(!ent){ mgToastMap('继续剧情后解锁'); return; }
      askJump(dec.node, ent);
    };
  });
  var curIdx = -1;
  nodes.forEach(function(n, i){ if(n.cls==='cur'){ curIdx = i; } });
  if(curIdx<0){ nodes.forEach(function(n, i){ if(n.cls==='pass' && n.isDec){ curIdx = i; } }); }
  if(curIdx>0){
    var tw = sheet.querySelector('#treeWrap');
    tw.scrollTop = Math.max(0, nodes[curIdx].y - tw.clientHeight/2 + 30);
  }
  syncHud();
}
function closeMap(){
  var ov = document.getElementById('map');
  var sheet = document.getElementById('mapSheet');
  sheet.classList.remove('open');
  setTimeout(function(){ ov.style.display='none'; }, 360);
}

"""

src = src[:start] + new_fn + src[end:]

# askJump 里关闭面板的方式改为 closeMap
old_close = """  document.getElementById('jYes').onclick = function(){
    cf.style.display='none';
    document.getElementById('map').style.display='none';
    S = JSON.parse(JSON.stringify(ent.s));
    curImg = 0;
    go(node);
  };"""
new_close = """  document.getElementById('jYes').onclick = function(){
    cf.style.display='none';
    closeMap();
    S = JSON.parse(JSON.stringify(ent.s));
    curImg = 0;
    go(node);
  };"""
if old_close in src:
    src = src.replace(old_close, new_close, 1)
else:
    print("!! askJump close MISS")

# cover 的路线图按钮文案改为分支树
src = src.replace('>路线图</button>', '>分支树</button>', 1)

# syncHud 加剧情进度
old_hud = """function syncHud(){
  document.getElementById('hCash').textContent = fmt(S.cash);
  document.getElementById('hRep').textContent = S._settled ? repTier().name : '没人看好';
  document.getElementById('hStaff').textContent = S.helpers;
}"""
new_hud = """function syncHud(){
  document.getElementById('hCash').textContent = fmt(S.cash);
  document.getElementById('hRep').textContent = S._settled ? repTier().name : '没人看好';
  document.getElementById('hStaff').textContent = S.helpers;
  var n = (S.history || []).length;
  var waiting = NODES[S.node] && NODES[S.node].choice ? 1 : 0;
  document.getElementById('hMap').textContent = n + '/3' + (waiting ? ' ·待选' : '');
}"""
if old_hud in src:
    src = src.replace(old_hud, new_hud, 1)
else:
    print("!! syncHud MISS")

open(path, "w", encoding="utf-8").write(src)
print("PART2 WROTE OK")
