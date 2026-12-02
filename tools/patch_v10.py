# -*- coding: utf-8 -*-
# v0.10: 失败/死局4屏结局弧 + 双轮经营关卡(耐心条/重点桌/批次/投诉/跨轮继承)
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
        print("!! MISSALL:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new)

# ============ 1) S.complaints + failStats 状态 ============
rep("""  ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
  entered: {},
  history: [],
  log: [],
  node: 'cover'
};""",
"""  ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
  entered: {},
  history: [],
  log: [],
  complaints: [],
  node: 'cover'
};""")

repall("""    ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
    entered: {},
    history: [],
    log: [],
    node: 'cover'
  };""",
"""    ledger: [{a:3000, t:'开门余额', e:'「十二桌，一个都没退。」'}],
    entered: {},
    history: [],
    log: [],
    complaints: [],
    node: 'cover'
  };""")

# ============ 2) 结局弧节点 ============
rep("""  dead1:{death:true}
};""",
"""  dead1:{death:true},

  /* 死局弧：起承转合 */
  d1a:{img:6, next:'d1b', lines:[
    {t:'你接过刘顺递来的转席单，笔尖落在签名栏。'},
    {t:'十二桌陆续起身。老太太被家人搀出门，走到门帘边回头看了一眼。'},
    {sp:'老太太', t:'"走吧。这店，留不住人。"'}
  ], btn:'继续'},
  d1b:{img:3, next:'d1c', lines:[
    {t:'当晚，债主来收冷柜抵那八百。'},
    {t:'阿禾把围裙叠好，问了句明天还开门吗，没等到回答。'},
    {t:'陈姐那张六百的工资条，还压在账本里，没动。'}
  ], btn:'继续'},
  d1c:{img:3, next:'dead1', lines:[
    {t:'第二天清晨，回春楼的门板上贴出一张转让纸。'},
    {sp:'刘顺', t:'电话里说："合作愉快。"'},
    {t:'全城都在等这一天。他们等到了。'}
  ], btn:'看看这一晚的账'},

  /* 上菜失败弧：起承转合 */
  f1a:{img:6, next:'f1b', linesFn:function(){
    var which = S.flags.failedGame === 'g2' ? '热菜' : '凉菜';
    return [
      {t:'计时归零。出菜口还压着'+which+'，没人来端。'},
      {t:'老太太把筷子搁在碗上，站了起来。'},
      {sp:'老太太', t:'"不等了。八十岁，不等这个。"'}
    ];
  }, btn:'继续'},
  f1b:{img:3, next:'f1c', lines:[
    {t:'十二桌陆续起身，主家按没上的桌退钱。'},
    {t:'退桌的、没动的菜、欠着的薪和债，都在这一夜对清。'},
    {t:'老街上有人开始说：回春楼，办砸了一场八十寿宴。'}
  ], btn:'继续'},
  f1c:{img:3, next:'f1d', lines:[
    {t:'阿禾把围裙挂回门后，没说话。'},
    {t:'你合上账本。这一晚，没能开下去。'}
  ], btn:'看看这一晚的账'},
  f1d:{failcard:true}
};""")

# s09 的 c 选项指向死局弧起点
rep("""    c:{label:'把十二桌转给福满楼，收九百六。', sub:'刘顺笑着递过转席单 · 现在 +960 元', fb:'dead1',""",
"""    c:{label:'把十二桌转给福满楼，收九百六。', sub:'刘顺笑着递过转席单 · 现在 +960 元', fb:'d1a',""")

# ============ 3) 失败卡渲染（f1d） ============
rep("""function renderDeath(nd){""",
"""function renderFailEnd(nd){
  var firstTime = unlockAchievement('hold');
  stage.innerHTML = '';
  var st = S.failStats || {left:0, comp:0};
  var d = document.createElement('div'); d.className='death';
  d.innerHTML = '<div class="death-stamp">散席</div>'+
    '<div class="death-et">结局 · 这一晚，没撑住</div>'+
    '<div class="death-copy">十二桌没等到底。<br>老太太起身的那一刻，这一晚就定了。<br>你合上账本——明天，再开一次吧。</div>'+
    '<div class="death-stats">'+
      '<div><b>'+st.left+'</b><span>没端上的盘</span></div>'+
      '<div><b>'+st.comp+'</b><span>投诉桌</span></div>'+
      '<div><b>崩</b><span>口碑</span></div>'+
    '</div>';
  stage.appendChild(d);
  acts.innerHTML = '';
  var b1 = document.createElement('button'); b1.className='btn primary'; b1.type='button'; b1.textContent='从头再来';
  b1.onclick = function(){ try{ localStorage.removeItem('ot_save'); }catch(e){} resetState(); save(); renderCover(); };
  var b2 = document.createElement('button'); b2.className='btn ghost'; b2.type='button'; b2.textContent='回到上一个决定';
  b2.onclick = function(){ restoreCheckpoint(); };
  acts.appendChild(b1); acts.appendChild(b2);
  if(firstTime){ achToast('hold'); }
  S.log = S.log || [];
  var lastL = S.log[S.log.length-1];
  if(!lastL || lastL.node !== 'f1d'){
    S.log.push({node:'f1d', lines:[{t:'【结局】这一晚，没撑住——'+st.left+' 盘没上，'+st.comp+' 桌投诉，口碑崩了。'}]});
    save();
  }
}

function renderDeath(nd){""")

# render() 分发 failcard
rep("""  if(nd.game){ renderGame(nd); return; }
  if(nd.death){ renderDeath(nd); return; }""",
"""  if(nd.game){ renderGame(nd); return; }
  if(nd.death){ renderDeath(nd); return; }
  if(nd.failcard){ renderFailEnd(nd); return; }""")

# 成就表加第三个
rep("""var ACH_DEFS = [
  {id:'open_tonight', name:'今晚不关门', d:'把十二桌办到散席'},
  {id:'deal', name:'合作愉快', d:'把店卖了个好价钱'}
];""",
"""var ACH_DEFS = [
  {id:'open_tonight', name:'今晚不关门', d:'把十二桌办到散席'},
  {id:'deal', name:'合作愉快', d:'把店卖了个好价钱'},
  {id:'hold', name:'这一晚，没撑住', d:'让十二桌等到底了'}
];""")

# ============ 4) gameFail → 结局弧（去掉重试遮罩） ============
rep("""function gameFail(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  var wrap = stage.querySelector('.mg');
  if(wrap){ wrap.classList.add('shake','low'); }
  gameState = null; window.__mg = null;
  setTimeout(function(){
    var ov = document.createElement('div'); ov.className='failov';
    ov.innerHTML = '<div class="failcard"><div class="ft">手抖了</div>'+
      '<div class="fd">菜凉了，十二桌在等。这一盘，重来。</div>'+
      '<button class="btn primary" id="fgRetry" type="button">再来一次</button>'+
      '<button class="btn ghost" id="fgBack" type="button">回到上一个决定</button></div>';
    document.getElementById('wrap').appendChild(ov);
    ov.querySelector('#fgRetry').onclick = function(){ ov.remove(); go(S.node); };
    ov.querySelector('#fgBack').onclick = function(){ ov.remove(); restoreCheckpoint(); };
  }, 380);
}""",
"""function gameFail(){
  if(!gameState) return;
  clearInterval(gameState.timer);
  var wrap = stage.querySelector('.mg');
  if(wrap){ wrap.classList.add('shake','low'); }
  var left = gameState.def.dishes.length - gameState.served;
  S.failStats = {left:left, comp:(S.complaints||[]).length};
  S.flags.failedGame = (gameState.def === MG_DEFS.g2 || gameState.def === MG_DEFS.g2a) ? 'g2' : 'g1';
  gameState = null; window.__mg = null;
  setTimeout(function(){ go('f1a'); }, 420);
}""")

# ============ 5) 经营关卡：耐心条 + 重点桌 + 批次 + 投诉 ============
rep("""var MG_DEFS = {
  g1:{title:'先走凉菜', time:20, dishes:[['凉拌藕片',2,'D1'],['卤味拼盘',5,'D2'],['盐水花生',9,'D3']]},
  g2:{title:'最后几盘，自己扛住', time:18, dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']]},
  g2a:{title:'有人替你接住火候', time:18, dishes:[['红烧鱼',1,'D4'],['梅菜扣肉',6,'D6'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']]}
};
function mgDefFor(key){
  if(key === 'g2' && S.flags.backpay) return MG_DEFS.g2a;
  return MG_DEFS[key];
}""",
"""var MG_DEFS = {
  g1:{title:'先走凉菜', time:20, key:6,
      dishes:[['凉拌藕片',2,'D1'],['卤味拼盘',6,'D2'],['盐水花生',9,'D3']],
      pat:{base:14, key:15, riskT:11, risk:[]}},
  g2:{title:'最后几盘，自己扛住', time:18, key:6,
      dishes:[['红烧鱼',1,'D4'],['四喜丸子',4,'D5'],['梅菜扣肉',6,'D6'],['清炒时蔬',8,'D7'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],
      pat:{base:13, key:14, riskT:9, risk:[]}},
  g2a:{title:'有人替你接住火候', time:18, key:6,
      dishes:[['红烧鱼',1,'D4'],['梅菜扣肉',6,'D6'],['八宝饭',10,'D8'],['酸辣汤',12,'D9']],
      pat:{base:15, key:16, riskT:11, risk:[]}}
};
function mgDefFor(key){
  var def = MG_DEFS[key];
  if(key === 'g2' && S.flags.backpay) def = MG_DEFS.g2a;
  else if(key === 'g1' && S.flags.coolerPaid){ def.risk = [2,9]; }
  else if(key === 'g2' && S.flags.menuFull){ def.risk = [8,10]; }
  else if(key === 'g1'){ def.risk = []; }
  else if(key === 'g2'){ def.risk = []; }
  return def;
}
function patienceTicksFor(def, t){
  var p = def.pat;
  var v = (t === def.key) ? p.key : (def.risk.indexOf(t) >= 0 ? p.riskT : p.base);
  if(def === MG_DEFS.g2 || def === MG_DEFS.g2a){
    if((S.complaints||[]).indexOf(t) >= 0){ v -= 4; }
  }
  return v * 10;
}""")

# renderGame：耐心条/重点桌/批次
rep("""  var grid = wrap.querySelector('#mgGrid');
  for(var t=1;t<=12;t++){
    var td = document.createElement('div'); td.className='mt'; td.dataset.t=String(t);
    td.innerHTML = '<span class="mt-n">'+t+'</span><img class="mt-img" alt=""><span class="mt-d">·</span>';
    grid.appendChild(td);
  }

  var g = {def:def, left:def.time*10, served:0, sel:null, timer:null, combo:0, hov:null};
  gameState = g;
  window.__mg = g;

  var tray = wrap.querySelector('#mgTray');
  def.dishes.forEach(function(d){
    var card = document.createElement('div'); card.className='dish'; card.dataset.t=String(d[1]); card.dataset.k=d[2];
    card.innerHTML = '<img src="'+DISH[d[2]]+'" alt=""><span class="dc"><b>'+d[0]+'</b><i>'+d[1]+' 号桌</i></span>';
    tray.appendChild(card);
    bindDrag(card, g);
  });""",
"""  var grid = wrap.querySelector('#mgGrid');
  var g = {def:def, left:def.time*10, served:0, sel:null, timer:null, combo:0, hov:null,
           batch:1, batchShown:0, pats:{}, patMax:{}, complained:{}};
  for(var t=1;t<=12;t++){
    var td = document.createElement('div'); td.className='mt'; td.dataset.t=String(t);
    var isKey = (t === def.key);
    var isTarget = def.dishes.some(function(d){ return d[1] === t; });
    if(isKey) td.classList.add('key');
    td.innerHTML = '<span class="mt-n">'+t+(isKey?'<i>主</i>':'')+'</span>'+
      '<img class="mt-img" alt="">'+
      (isTarget ? '<span class="mt-pat"><span class="mt-pfill"></span></span>' : '<span class="mt-d">·</span>');
    grid.appendChild(td);
    if(isTarget){
      var pt = patienceTicksFor(def, t);
      g.pats[t] = pt; g.patMax[t] = pt;
    }
  }
  gameState = g;
  window.__mg = g;

  var tray = wrap.querySelector('#mgTray');
  var half = Math.ceil(def.dishes.length / 2);
  def.dishes.forEach(function(d, idx){
    var card = document.createElement('div'); card.className='dish'; card.dataset.t=String(d[1]); card.dataset.k=d[2];
    card.dataset.batch = idx < half ? '1' : '2';
    if(idx >= half){ card.style.display = 'none'; }
    card.innerHTML = '<img src="'+DISH[d[2]]+'" alt=""><span class="dc"><b>'+d[0]+'</b><i>'+d[1]+' 号桌</i></span>';
    tray.appendChild(card);
    if(idx < half){ g.batchShown++; bindDrag(card, g); }
  });""")

# serve()：批次推进 + 投诉冻结
rep("""function serve(card, td, g){
  if(card.classList.contains('done')) return;
  if(td.dataset.t === card.dataset.t){
    card.classList.remove('sel');
    card.classList.add('done');
    var name = card.querySelector('b').textContent;
    card.querySelector('i').textContent = '✓ 已上';
    td.classList.add('served','pop');
    var im = td.querySelector('.mt-img');
    if(im){ im.src = DISH[card.dataset.k]; }
    var n = td.querySelector('.mt-n'); if(n) n.style.display='none';
    td.querySelector('.mt-d').textContent = '✓ '+name;
    setTimeout(function(){ td.classList.remove('pop'); }, 320);
    g.served++;
    g.combo++;
    if(g.combo>=2){ mgMsg('连端 '+g.combo+' 桌！'); }
    if(g.sel===card) g.sel=null;
    if(g.served >= g.def.dishes.length){
      clearInterval(g.timer);
      mgMsg('十二桌，齐了！');
      setTimeout(gameSuccess, 560);
    }
  } else {""",
"""function serve(card, td, g){
  if(card.classList.contains('done')) return;
  if(td.dataset.t === card.dataset.t){
    card.classList.remove('sel');
    card.classList.add('done');
    var name = card.querySelector('b').textContent;
    card.querySelector('i').textContent = '✓ 已上';
    td.classList.add('served','pop');
    var im = td.querySelector('.mt-img');
    if(im){ im.src = DISH[card.dataset.k]; }
    var n = td.querySelector('.mt-n'); if(n){ n.style.display = 'none'; }
    var pat = td.querySelector('.mt-pat'); if(pat){ pat.classList.add('full'); }
    delete g.pats[td.dataset.t];
    setTimeout(function(){ td.classList.remove('pop'); }, 320);
    g.served++;
    g.combo++;
    if(g.combo>=2){ mgMsg('连端 '+g.combo+' 桌！'); }
    if(g.sel===card) g.sel=null;
    /* 批次推进 */
    if(card.dataset.batch === '1' && g.batch === 1){
      var b1 = g.def.dishes.filter(function(d,i){ return i < Math.ceil(g.def.dishes.length/2); }).length;
      var doneB1 = trayCardsDone(g, '1');
      if(doneB1 >= b1){
        g.batch = 2;
        revealBatch2(g);
      }
    }
    if(g.served >= g.def.dishes.length){
      clearInterval(g.timer);
      mgMsg('十二桌，齐了！');
      setTimeout(gameSuccess, 560);
    }
  } else {""")

# 辅助函数 revealBatch2/trayCardsDone（插在 serve 前）
rep("""function serve(card, td, g){""",
"""function trayCardsDone(g, batch){
  return [...document.querySelectorAll('#mgTray .dish')].filter(function(c){
    return c.dataset.batch === batch && c.classList.contains('done');
  }).length;
}
function revealBatch2(g){
  [...document.querySelectorAll('#mgTray .dish')].forEach(function(c, i){
    if(c.dataset.batch === '2'){
      c.style.display = '';
      c.style.opacity = 0;
      setTimeout(function(){ c.style.transition='opacity .4s'; c.style.opacity = 1; }, 60);
      bindDrag(c, g);
    }
  });
  mgMsg('下一批出锅了！');
}

function serve(card, td, g){""")

# 计时 tick：耐心衰减 + 投诉 + 重点桌崩盘
rep("""  var fill = wrap.querySelector('#mgF'), num = wrap.querySelector('#mgT');
  g.timer = setInterval(function(){
    g.left--;
    var frac = Math.max(0, g.left/(def.time*10));
    fill.style.width = (frac*100)+'%';
    fill.style.background = frac<0.3 ? '#B4552D' : '#C9A15A';
    num.textContent = Math.max(0, Math.ceil(g.left/10));
    wrap.classList.toggle('low', frac<0.3);
    if(g.left<=0){ clearInterval(g.timer); gameFail(); }
  }, 100);""",
"""  var fill = wrap.querySelector('#mgF'), num = wrap.querySelector('#mgT');
  g.timer = setInterval(function(){
    g.left--;
    var frac = Math.max(0, g.left/(def.time*10));
    fill.style.width = (frac*100)+'%';
    fill.style.background = frac<0.3 ? '#B4552D' : '#C9A15A';
    num.textContent = Math.max(0, Math.ceil(g.left/10));
    wrap.classList.toggle('low', frac<0.3);
    /* 耐心衰减 */
    Object.keys(g.pats).forEach(function(t){
      g.pats[t] -= 1;
      var cell = grid.querySelector('.mt[data-t="'+t+'"]');
      var bar = cell && cell.querySelector('.mt-pfill');
      if(bar){
        var p = Math.max(0, g.pats[t] / g.patMax[t]);
        bar.style.width = (p*100)+'%';
        bar.style.background = p < 0.35 ? '#B4552D' : (t == def.key ? '#C9A15A' : '#8FA06A');
      }
      if(g.pats[t] <= 0){
        if(t == def.key){
          clearInterval(g.timer);
          mgMsg('老太太起身了！');
          gameFail();
        } else if(!g.complained[t]){
          g.complained[t] = 1;
          S.complaints = S.complaints || [];
          if(S.complaints.indexOf(+t) < 0){ S.complaints.push(+t); }
          save();
          if(cell){ cell.classList.add('compl'); }
          mgMsg(t+' 号桌等急了，投诉！口碑 −1');
        }
      }
    });
    if(g.left<=0){ clearInterval(g.timer); gameFail(); }
  }, 100);""")

# ============ 6) 结算：投诉扣口碑 + 账本投诉行 ============
rep("""  if(!S._settled){
    S.rep = (S.flags.menuSign ? 3 : 2) + (S.flags.refund ? 1 : 0);
    S._settled = 1;
    markEnding('normal');""",
"""  if(!S._settled){
    S.rep = Math.max(0, (S.flags.menuSign ? 3 : 2) + (S.flags.refund ? 1 : 0) - (S.complaints || []).length);
    S._settled = 1;
    (S.complaints || []).forEach(function(t){
      S.ledger.push({a:0, t:t+' 号桌投诉', e:'等菜等到起身，口碑 −1。'});
    });
    markEnding('normal');""")

# tierWhy 附带投诉说明
rep("""  var tierWhy = S.flags.refund ? '十二桌亲手拿到了退款凭证。'
    : (S.flags.menuSign ? '三道招牌菜卖空，连老太太都想留一盘。' : '鱼肘子齐上，老太太把碗翻了回来。');""",
"""  var compNote = (S.complaints || []).length ? '（'+S.complaints.length+' 桌投诉，口碑折损）' : '';
  var tierWhy = (S.flags.refund ? '十二桌亲手拿到了退款凭证。'
    : (S.flags.menuSign ? '三道招牌菜卖空，连老太太都想留一盘。' : '鱼肘子齐上，老太太把碗翻了回来。')) + compNote;""")

# ============ 7) 选项多轴副标 ============
rep("""    a:{label:'当面付钱，留柜。', sub:'现金 −800 · 余额 2,200', fb:'s04a',""",
"""    a:{label:'当面付钱，留柜。', sub:'现金 −800 · 2/9 桌耐心紧', fb:'s04a',""")
rep("""    b:{label:'签字留柜，宴后结清。', sub:'现在 0 · 宴后现金 −1,000', fb:'s04b',""",
"""    b:{label:'签字留柜，宴后结清。', sub:'宴后 −1,000 · 席面从容', fb:'s04b',""")
rep("""    a:{label:'加价补货，照原菜单上。', sub:'现金 −700 · 补齐鱼、肘子、虾', fb:'s09a',""",
"""    a:{label:'加价补货，照原菜单上。', sub:'现金 −700 · 晚开工 8/10 桌要抢', fb:'s09a',""")
rep("""    b:{label:'换三道招牌菜。', sub:'现金 −400 · 酱肉、脆藕、酒酿圆子', fb:'s09b',""",
"""    b:{label:'换三道招牌菜。', sub:'现金 −400 · 早开工 席面宽', fb:'s09b',""")

# ============ 8) s18b 跨轮回声 ============
rep("""  s18b:{img:2, next:'g2', linesFn:function(){
    if(S.flags.backpay) return [
      {t:'陈姐拍了两下铲子。'},
      {sp:'陈姐', t:'"大半我来端。这四盘最烫——你盯住，别让热菜凉了。"'},
      {t:'你把袖口一挽。'}
    ];
    return [
      {sp:'阿禾', t:'"陈姐不在……六盘全、全得咱们上！老板你顶主力，我喊桌号！"'},
      {t:'灶口的热气扑上来。你把袖口一挽。'}
    ];
  }, btn:'继续'},""",
"""  s18b:{img:2, next:'g2', linesFn:function(){
    var echo = '';
    if((S.complaints||[]).length){
      echo = '方才投诉过的那几桌，脸色还没缓过来。';
    }
    if(S.flags.backpay) return [
      {t:'陈姐拍了两下铲子。'},
      {sp:'陈姐', t:'"大半我来端。这四盘最烫——你盯住，别让热菜凉了。"'},
      {t:(echo || '你把袖口一挽。')}
    ];
    return [
      {sp:'阿禾', t:'"陈姐不在……六盘全、全得咱们上！老板你顶主力，我喊桌号！"'},
      {t:(echo || '灶口的热气扑上来。你把袖口一挽。')}
    ];
  }, btn:'继续'},""")

# ============ 9) CSS：重点桌/耐心条/投诉态/批次 ============
rep("""/* minigame */""",
"""/* minigame */
.mt.key{border-color:#C9A15A;box-shadow:0 0 0 2px rgba(201,161,90,.25);}
.mt.key .mt-n i{font-style:normal;font-size:10px;color:#C9A15A;font-weight:800;margin-left:3px;vertical-align:2px;}
.mt .mt-pat{display:block;width:80%;height:5px;background:#EFE7D6;border-radius:3px;overflow:hidden;margin-top:3px;}
.mt .mt-pfill{display:block;height:100%;width:100%;background:#8FA06A;transition:width .12s linear;}
.mt.served .mt-pat{opacity:.4;}
.mt.served .mt-pfill{width:100%;background:#6B8B52;}
.mt.compl{border-color:#B4552D;}
.mt.compl .mt-pfill{background:#B4552D;}

/* minigame 原有 */""")

# 测试钩子：强制投诉/重点桌崩
rep("""window.otFinishGame = function(ok){ if(!gameState) return; if(ok) gameSuccess(); else gameFail(); };""",
"""window.otFinishGame = function(ok){ if(!gameState) return; if(ok) gameSuccess(); else gameFail(); };
window.otComplaint = function(t){ if(!gameState) return; gameState.complained[t]=1; S.complaints=S.complaints||[]; if(S.complaints.indexOf(+t)<0) S.complaints.push(+t); save(); var c=stage.querySelector('.mt[data-t="'+t+'"]'); if(c){c.classList.add('compl');} };""")

# 版本号
rep("v0.9.0 build: template", "v0.10.0 build: template")

if src != orig:
    open(path, "w", encoding="utf-8").write(src)
    print("V10 WROTE OK")
else:
    print("NO CHANGES")
