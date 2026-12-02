# -*- coding: utf-8 -*-
# v0.9: g2 分支 + 剧情 log + 分支树收集制
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
orig = src

def rep(old, new):
    global src
    if old not in src:
        print("!! MISS:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new, 1)

def repall(old, new):
    global src
    if old not in src:
        print("!! MISS-ALL:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new)

# ---------- 1) g2 按路线分化 ----------
rep("""var MG_DEFS = {
  g1:{title:'先走凉菜', time:20, dishes:[['凉拌藕片',2,'D1'],['卤味拼盘',5,'D2'],['盐水花生',9,'D3']]},
  g2:{title:'热菜十二桌', time:18, dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']]}
};""",
"""var MG_DEFS = {
  g1:{title:'先走凉菜', time:20, dishes:[['凉拌藕片',2,'D1'],['卤味拼盘',5,'D2'],['盐水花生',9,'D3']]},
  g2:{title:'最后几盘，自己扛住', time:18, dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']]},
  g2a:{title:'有人替你接住火候', time:18, dishes:[['红烧鱼',1,'D4'],['梅菜扣肉',6,'D6'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']]}
};
function mgDefFor(key){
  if(key === 'g2' && S.flags.backpay) return MG_DEFS.g2a;
  return MG_DEFS[key];
}""")

rep("function renderGame(nd){\n  var def = MG_DEFS[nd.game];",
    "function renderGame(nd){\n  var def = mgDefFor(nd.game);")

# s18b 动机桥分路台词
rep("""  s18b:{img:2, next:'g2', linesFn:function(){
    if(S.flags.backpay) return [
      {t:'陈姐拍了两下铲子。'},
      {sp:'陈姐', t:'"热菜堵在出菜口了。老板，你来端，我喊桌号。"'},
      {t:'你把袖口一挽。'}
    ];
    return [
      {sp:'阿禾', t:'"出菜口堆、堆满了——老板，你来端，我喊桌号！"'},
      {t:'你把袖口一挽。'}
    ];
  }, btn:'继续'},""",
"""  s18b:{img:2, next:'g2', linesFn:function(){
    if(S.flags.backpay) return [
      {t:'陈姐拍了两下铲子。'},
      {sp:'陈姐', t:'"大半我来端。这四盘最烫——你盯住，别让热菜凉了。"'},
      {t:'你把袖口一挽。'}
    ];
    return [
      {sp:'阿禾', t:'"陈姐不在……六盘全、全得咱们上！老板你顶主力，我喊桌号！"'},
      {t:'灶口的热气扑上来。你把袖口一挽。'}
    ];
  }, btn:'继续'},""")

# ---------- 2) 剧情 log ----------
rep("""  ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
  entered: {},
  history: [],
  node: 'cover'
};""",
"""  ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
  entered: {},
  history: [],
  log: [],
  node: 'cover'
};""")

repall("""    ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
    entered: {},
    history: [],
    node: 'cover'
  };""",
"""    ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
    entered: {},
    history: [],
    log: [],
    node: 'cover'
  };""")

# 记录函数（插在 fmt 之后）
rep("""function fmt(n){ return n.toLocaleString('zh-CN'); }""",
"""function fmt(n){ return n.toLocaleString('zh-CN'); }

/* ---------- 剧情回顾 log ---------- */
function recordLog(lines){
  if(!lines || !lines.length) return;
  S.log = S.log || [];
  var last = S.log[S.log.length-1];
  if(last && last.node === S.node) return;
  var entry = {node:S.node, lines:[]};
  lines.forEach(function(l){
    if(l.end) return;
    entry.lines.push({sp:l.sp||'', t:l.t||'', note:l.note||'', nt:l.nt||''});
  });
  if(entry.lines.length){
    S.log.push(entry);
    if(S.log.length > 150) S.log.shift();
    save();
  }
}
function openLog(){
  var ov = document.getElementById('logov');
  var sheet = document.getElementById('logSheet');
  ov.style.display='block';
  requestAnimationFrame(function(){ sheet.classList.add('open'); });
  var html = '<div class="sheet-head"><span class="sheet-title">剧情回顾</span>'+
    '<button class="sheet-close" id="logClose" type="button">✕</button></div>'+
    '<div class="sheet-sub">本局走过的每一句话</div>'+
    '<div class="tree-wrap" id="logWrap">';
  (S.log || []).forEach(function(entry){
    html += '<div class="logseg">';
    entry.lines.forEach(function(l){
      if(l.note){
        html += '<div class="lognote"><span class="nt">'+(l.nt||'单据')+'</span>'+escapeHtml(l.note)+'</div>';
      } else if(l.sp){
        var av = AVATARS[l.sp];
        html += '<div class="logrow dlg"><img class="av" src="'+(av?av.img:'')+'" alt="">'+
          '<div class="bub"><span class="who"'+(av?' style="color:'+av.color+'"':'')+'>'+escapeHtml(l.sp)+'</span>'+
          '<span class="quote">'+escapeHtml(l.t)+'</span></div></div>';
      } else {
        html += '<div class="lognar">'+escapeHtml(l.t)+'</div>';
      }
    });
    html += '</div>';
  });
  if(!(S.log||[]).length) html += '<div class="lognar" style="text-align:center;color:var(--muted);">（还没有记录）</div>';
  html += '</div>';
  sheet.innerHTML = html;
  sheet.querySelector('#logClose').onclick = closeLog;
  ov.onclick = function(e){ if(e.target === ov){ closeLog(); } };
  var lw = sheet.querySelector('#logWrap');
  if(lw) lw.scrollTop = lw.scrollHeight;
}
function closeLog(){
  var ov = document.getElementById('logov');
  var sheet = document.getElementById('logSheet');
  sheet.classList.remove('open');
  setTimeout(function(){ ov.style.display='none'; }, 360);
}""")

# render() 里记录（lines 计算之后）
rep("""  var copy = document.createElement('div'); copy.className='copy';
  var lines = nd.linesFn ? nd.linesFn() : (nd.lines || []);
  var total = lines.length;
  lines.forEach(function(l,i){ copy.appendChild(lineHtml(l,i)); });
  stage.appendChild(copy);""",
"""  var copy = document.createElement('div'); copy.className='copy';
  var lines = nd.linesFn ? nd.linesFn() : (nd.lines || []);
  var total = lines.length;
  lines.forEach(function(l,i){ copy.appendChild(lineHtml(l,i)); });
  stage.appendChild(copy);
  recordLog(lines);""")

# 结算与死局的 log 摘要
rep("""    if(unlockAchievement('open_tonight')){ achToast('open_tonight'); }""",
"""    if(unlockAchievement('open_tonight')){ achToast('open_tonight'); }
    S.log = S.log || [];
    S.log.push({node:'settle', lines:[{t:'【结算】期末现金 '+fmt(S.cash)+' 元 · 口碑 '+repTier().name+' · '+tierEndName()}]});
    save();""")

rep("""function renderDeath(nd){
  var firstTime = unlockAchievement('deal');""",
"""function tierEndName(){ return S.flags.backpay ? '账清了，人回来了' : '十二桌作证'; }
function renderDeath(nd){
  var firstTime = unlockAchievement('deal');
  markEnding('deal');
  S.log = S.log || [];
  var lastL = S.log[S.log.length-1];
  if(!lastL || lastL.node !== 'dead1'){
    S.log.push({node:'dead1', lines:[{t:'【结局】合作愉快——十二桌转给福满楼，收九百六。回春楼，贴出了转让纸。'}]});
    save();
  }""")

# log 按钮 HTML
rep("""  <div id="delta"></div>""",
"""  <div id="delta"></div>
  <button id="logBtn" type="button">记录</button>""")

rep("""  <div id="map"><div class="sheet" id="mapSheet"></div></div>""",
"""  <div id="map"><div class="sheet" id="mapSheet"></div></div>
  <div id="logov"><div class="sheet" id="logSheet"></div></div>""")

# wire 按钮
rep("""document.getElementById('hudMap').onclick = function(){ renderMap(); };""",
"""document.getElementById('hudMap').onclick = function(){ renderMap(); };
document.getElementById('logBtn').onclick = function(){ openLog(); };""")

# ---------- 3) 分支树收集制 ----------
rep("""/* ---------- 成就系统 ---------- */""",
"""/* ---------- 分支树收集（跨局持久） ---------- */
function markTree(node, k){
  var t = {};
  try{ t = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}
  t[node] = t[node] || {};
  t[node][k] = 1;
  try{ localStorage.setItem('ot_tree', JSON.stringify(t)); }catch(e){}
}
function markEnding(kind){
  var t = {};
  try{ t = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}
  t.endings = t.endings || {};
  t.endings[kind] = 1;
  try{ localStorage.setItem('ot_tree', JSON.stringify(t)); }catch(e){}
}
function treeStats(){
  var t = {};
  try{ t = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}
  var total = 0, tried = 0;
  DEC_META.forEach(function(dec){
    Object.keys(dec.opts).forEach(function(k){
      total += 1;
      if(t[dec.node] && t[dec.node][k]) tried += 1;
    });
  });
  var ends = t.endings || {};
  return {tried:tried, total:total, ends:(ends.normal?1:0)+(ends.deal?1:0)};
}

/* ---------- 成就系统 ---------- */""")

# 选择落子时标记
rep("""          var ch = NODES[S.node].choice[b._k];
          ch.apply();
          S.route = (S.route || '') + (b._k==='a'?'A':b._k==='b'?'B':'C');
          markPicked(b._k);
          save();
          go(ch.fb);""",
"""          var ch = NODES[S.node].choice[b._k];
          ch.apply();
          S.route = (S.route || '') + (b._k==='a'?'A':b._k==='b'?'B':'C');
          markPicked(b._k);
          markTree(S.node, b._k);
          save();
          go(ch.fb);""")

# 结算标记 normal 结局
rep("""    S.log = S.log || [];
    S.log.push({node:'settle', lines:[{t:'【结算】期末现金 '+fmt(S.cash)+' 元 · 口碑 '+repTier().name+' · '+tierEndName()}]});
    save();""",
"""    markEnding('normal');
    S.log = S.log || [];
    S.log.push({node:'settle', lines:[{t:'【结算】期末现金 '+fmt(S.cash)+' 元 · 口碑 '+repTier().name+' · '+tierEndName()}]});
    save();""")

# renderMap：chips 三态 + 进度行
rep("""  chips.forEach(function(c){
    var di = 0;
    for(var i=0;i<DEC_META.length;i++){ if(DEC_META[i].node===c.node){ di=i; } }
    var decY = nodeYs[di+1];
    var d = 'M '+NCX+' '+(decY+NW)+' C '+(NCX+30)+' '+(decY+NW+10)+', '+(CX-30)+' '+(c.y+13)+', '+(CX-2)+' '+(c.y+13);
    mkPath(d, c.picked ? '#6B8B52' : '#D8CFC0', c.picked ? 2.5 : 1.5, c.picked ? null : '4 4', c.picked);
  });""",
"""  var tr = {};
  try{ tr = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}
  chips.forEach(function(c){
    var di = 0;
    for(var i=0;i<DEC_META.length;i++){ if(DEC_META[i].node===c.node){ di=i; } }
    var decY = nodeYs[di+1];
    var wasTried = tr[c.node] && tr[c.node][c.k];
    var d = 'M '+NCX+' '+(decY+NW)+' C '+(NCX+30)+' '+(decY+NW+10)+', '+(CX-30)+' '+(c.y+13)+', '+(CX-2)+' '+(c.y+13);
    mkPath(d, c.picked ? '#6B8B52' : (wasTried ? '#C9A15A' : '#D8CFC0'),
      c.picked ? 2.5 : (wasTried ? 2 : 1.5), c.picked ? null : '4 4', c.picked);
  });""")

rep("""  chips.forEach(function(c){
    html += '<div class="tchip'+(c.picked?' on':'')+'" data-node="'+c.node+'" data-k="'+c.k+
      '" style="top:'+c.y+'px;animation-delay:'+c.d+'"><b>'+(c.k==='a'?'A':c.k==='b'?'B':'C')+'</b>'+c.label+
      (c.picked?'<span style="margin-left:auto;font-size:10px;color:#6B8B52;">● 本局</span>':'')+'</div>';
  });""",
"""  var tr2 = {};
  try{ tr2 = JSON.parse(localStorage.getItem('ot_tree')||'{}'); }catch(e){}
  chips.forEach(function(c){
    var wasTried = tr2[c.node] && tr2[c.node][c.k];
    var cls = c.picked ? ' on' : (wasTried ? ' tried' : '');
    var tag = c.picked ? '<span style="margin-left:auto;font-size:10px;color:#6B8B52;">● 本局</span>'
      : (wasTried ? '<span style="margin-left:auto;font-size:10px;color:#C9A15A;">✓ 试过</span>' : '');
    html += '<div class="tchip'+cls+'" data-node="'+c.node+'" data-k="'+c.k+
      '" style="top:'+c.y+'px;animation-delay:'+c.d+'"><b>'+(c.k==='a'?'A':c.k==='b'?'B':'C')+'</b>'+c.label+tag+'</div>';
  });""")

# 面板副题带进度
rep("""  sheet.innerHTML = '<div class="sheet-head"><span class="sheet-title">今晚的选择</span>'+
    '<button class="sheet-close" id="mapClose" type="button">✕</button></div>'+
    '<div class="sheet-sub">剧情线 · 分支树</div>'+
    '<div class="tree-wrap" id="treeWrap">'+html+'</div>';""",
"""  var ts = treeStats();
  sheet.innerHTML = '<div class="sheet-head"><span class="sheet-title">今晚的选择</span>'+
    '<button class="sheet-close" id="mapClose" type="button">✕</button></div>'+
    '<div class="sheet-sub">剧情线 · 分支树 · 分支 '+ts.tried+'/'+ts.total+' · 结局 '+ts.ends+'/2</div>'+
    '<div class="tree-wrap" id="treeWrap">'+html+'</div>';""")

# ---------- 4) CSS ----------
rep("""/* confirm */""",
"""/* log 剧情回顾 */
#logBtn{position:fixed;top:calc(64px + env(safe-area-inset-top));right:12px;z-index:5;
  font-size:11px;color:var(--muted);background:rgba(250,247,240,.88);border:1px solid var(--line);
  border-radius:999px;padding:3px 12px;font-family:inherit;}
#logov{position:fixed;inset:0;background:rgba(42,38,32,.45);z-index:31;display:none;}
#logov .sheet{position:absolute;left:0;right:0;bottom:0;max-height:88dvh;background:var(--bg);
  border-radius:22px 22px 0 0;padding:14px 16px calc(16px + env(safe-area-inset-bottom));
  transform:translateY(102%);transition:transform .35s cubic-bezier(.2,.8,.2,1);
  overflow:hidden;display:flex;flex-direction:column;}
#logov .sheet.open{transform:translateY(0);}
.logseg{border-top:1px dashed #EFE7D6;padding:8px 0 2px;}
.logseg:first-child{border-top:none;}
.logrow{display:flex;align-items:flex-start;gap:8px;margin-bottom:6px;}
.logrow .av{width:28px;height:28px;flex:0 0 28px;border-radius:50%;border:1.5px solid #E5DCCB;margin-top:2px;}
.logrow .bub{flex:1 1 auto;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:5px 10px;}
.logrow .bub .who{display:block;font-size:11px;font-weight:800;}
.logrow .bub .quote{display:block;font-size:14.5px;line-height:1.6;}
.lognar{font-size:14px;color:var(--muted);line-height:1.7;margin:4px 2px 6px;}
.lognote{background:var(--paper);border:1px dashed #D8C9A8;border-radius:8px;padding:6px 10px;margin:4px 0 8px;
  font-family:"Kaiti SC",KaiTi,STKaiti,serif;color:#6B5B3E;font-size:13.5px;}
.lognote .nt{font-size:10px;letter-spacing:1px;color:#B49B6C;display:block;margin-bottom:2px;}

/* 分支树 tried 态 */
.tchip.tried{border-color:#C9A15A;}
.tchip.tried b{background:#C9A15A;color:#fff;border-color:#C9A15A;}

/* confirm */""")

# 版本号
rep("v0.8.0 build: template", "v0.9.0 build: template")

if src != orig:
    open(path, "w", encoding="utf-8").write(src)
    print("V09 WROTE OK")
else:
    print("NO CHANGES")
