# -*- coding: utf-8 -*-
# v0.11: 钩子B(收条讨席) + 跨局图鉴树 + 加菜单($360) + 转席确认 + 催菜预警
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
orig = src

def rep(old, new):
    global src
    if old not in src:
        print("!! MISS:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new, 1)

# ============ 1) 开场钩子 B：旧收条讨席 ============
rep("""  s01:{img:1, lines:[
    {t:'债主把手推车抵在冷柜底下。'},
    {t:'"八百，柜子给你留到明天。要不我现在拉走。"'},
    {t:'伙计掀开门帘，压低声音："老板，寿宴主家到了。十二桌，一个都没退。"'},
    {t:'你点开余额。3,000 元。'}
  ], btn:'继续'},""",
"""  s01:{img:1, lines:[
    {t:'开席前，老太太把一张三十年前的收条拍在柜台上。'},
    {sp:'老太太', t:'"十二桌，我付过了。你师傅收的钱。"'},
    {t:'落款是师傅的名字。这钱，早随他埋进了土里。'},
    {t:'后厨等钱买菜。你点开余额——3,000 元。'}
  ], btn:'继续'},""")

# ============ 2) 加菜单微决策 s18c（在 s18b 之后、g2 之前） ============
rep("""  s18b:{img:2, next:'g2', linesFn:function(){""",
"""  s18c:{img:2, next:'g2', lines:[
    {t:'出菜口前，两桌客人探过头来。'},
    {sp:'客人', t:'"寿宴加菜还接吗？三道热菜，现结。"'},
    {t:'一盘一百二，三盘三百六。接了，这锅热菜就得挤着出。'}
  ], choice:{
    a:{label:'接单，现结三百六。', sub:'加 3 盘 · 每盘到账 120 · 出锅更挤', fb:'g2', extra:1},
    b:{label:'不接，先保十二桌。', sub:'不加菜 · 出锅从容', fb:'g2'}
  }},

  s18b:{img:2, next:'s18c', linesFn:function(){""")

# 选择 handler 支持 extra 标记
rep("""        b.onclick = function(){
          var ch = NODES[S.node].choice[b._k];
          ch.apply();
          S.route = (S.route || '') + (b._k==='a'?'A':b._k==='b'?'B':'C');
          markPicked(b._k);
          markTree(S.node, b._k);
          save();
          go(ch.fb);
        };""",
"""        b.onclick = function(){
          var ch = NODES[S.node].choice[b._k];
          if(ch.confirm){
            showDealConfirm(function(){
              ch.apply();
              S.route = (S.route || '') + 'C';
              markPicked('c');
              markTree(S.node, 'c');
              save();
              go(ch.fb);
            });
            return;
          }
          if(ch.extra){ S.flags.extraOrder = 1; }
          ch.apply();
          var letter = (b._k==='a'?'A':b._k==='b'?'B':'C');
          if(S.node !== 's18c'){ S.route = (S.route || '') + letter; }
          markPicked(b._k);
          if(S.node !== 's18c'){ markTree(S.node, b._k); }
          save();
          go(ch.fb);
        };""")

# ============ 3) g2 加菜单注入 ============
rep("""function mgDefFor(key){
  var def = MG_DEFS[key];
  if(key === 'g2' && S.flags.backpay) def = MG_DEFS.g2a;
  if(!def.risk){ def.risk = []; }
  if(key === 'g1' && S.flags.coolerPaid){ def.risk = [1,2]; }
  else if(key === 'g2' && S.flags.menuFull){ def.risk = [8,10]; }
  else if(key === 'g1'){ def.risk = []; }
  else if(key === 'g2'){ def.risk = []; }
  return def;
}""",
"""var EXTRA_DISHES = [['小炒肉加菜',3,'D5'],['干锅花菜加菜',5,'D7'],['糖醋排骨加菜',11,'D4']];
function mgDefFor(key){
  var def = MG_DEFS[key];
  if(key === 'g2' && S.flags.backpay) def = MG_DEFS.g2a;
  if(!def.risk){ def.risk = []; }
  if(key === 'g1' && S.flags.coolerPaid){ def.risk = [1,2]; }
  else if(key === 'g2' && S.flags.menuFull){ def.risk = [8,10]; }
  else if(key === 'g1'){ def.risk = []; }
  else if(key === 'g2'){ def.risk = []; }
  if(key === 'g2' && S.flags.extraOrder){
    var nd = JSON.parse(JSON.stringify(def));
    nd.title = nd.title + ' · 带着加单';
    nd.dishes = nd.dishes.concat(EXTRA_DISHES.map(function(d){ return d.concat(['X']); }));
    return nd;
  }
  return def;
}""")

# 菜盘渲染支持 X 标记 + serve 加菜到账
rep("""  def.dishes.forEach(function(d, idx){
    var card = document.createElement('div'); card.className='dish'; card.dataset.t=String(d[1]); card.dataset.k=d[2];
    card.dataset.batch = idx < half ? '1' : '2';""",
"""  def.dishes.forEach(function(d, idx){
    var card = document.createElement('div'); card.className='dish'; card.dataset.t=String(d[1]); card.dataset.k=d[2];
    if(d[3] === 'X'){ card.classList.add('extra'); }
    card.dataset.batch = idx < half ? '1' : '2';""")

rep("""    var name = card.querySelector('b').textContent;
    card.querySelector('i').textContent = '✓ 已上';""",
"""    var name = card.querySelector('b').textContent;
    if(card.classList.contains('extra')){
      gain(120, td.dataset.t+' 号桌加菜签收', '客人当场现结 120 元。');
    }
    card.querySelector('i').textContent = '✓ 已上';""")

# 加菜 CSS（金边区分）
rep("""/* minigame 原有 */""",
"""/* minigame 原有 */
.dish.extra{border-color:#C9A15A;background:#FBF3E4;}
.dish.extra .dc i{color:#9C6B1E;}""")

# ============ 4) 转席确认（整宴转手） ============
rep("""    c:{label:'把十二桌转给福满楼，收九百六。', sub:'刘顺笑着递过转席单 · 现在 +960 元', fb:'d1a',
       apply:function(){ S.flags.soldOut=1; }}""",
"""    c:{label:'整宴转手，收九百六。', sub:'会结束今晚 · 需再确认', fb:'d1a', confirm:1,
       apply:function(){ S.flags.soldOut=1; }}""")

rep("""function mgToastMap(text){""",
"""function showDealConfirm(onYes){
  var cf = document.getElementById('confirm');
  cf.style.display='flex';
  cf.innerHTML = '<div class="card">'+
    '<div class="ct">整宴转手？</div>'+
    '<div class="cd">十二桌归对门承办，你收九百六。<br>今晚，到此为止。</div>'+
    '<button class="btn ghost" id="dcNo" type="button">把单拿回</button>'+
    '<button class="btn primary" id="dcYes" type="button">签字交席</button>'+
  '</div>';
  document.getElementById('dcNo').onclick = function(){ cf.style.display='none'; };
  document.getElementById('dcYes').onclick = function(){ cf.style.display='none'; onYes(); };
}

function mgToastMap(text){""")

# ============ 5) 催菜预警（耐心 < 35% 显示催菜） ============
rep("""      if(g.pats[t] <= 0){""",
"""      if(cell && g.pats[t] > 0 && g.pats[t] < g.patMax[t] * 0.35 && !cell.classList.contains('urge')){
        cell.classList.add('urge');
        var dEl = cell.querySelector('.mt-d');
        if(dEl && !cell.classList.contains('served')){ dEl.textContent = '催菜'; }
      }
      if(g.pats[t] <= 0){""")

rep(""".mt.compl .mt-pfill{background:#B4552D;}""",
""".mt.compl .mt-pfill{background:#B4552D;}
.mt.urge{border-color:#C9A15A;}
.mt.urge .mt-d{color:#C9A15E;font-weight:700;}""")

# ============ 6) 结算：加菜单入账（已在 gain 时入账）+ 期末真值表测试可加 ============

if src != orig:
    open(path, "w", encoding="utf-8").write(src)
    print("V11 PART1 WROTE (hook/order/deal/urge)")
else:
    print("NO CHANGES")
