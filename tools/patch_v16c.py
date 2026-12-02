# -*- coding: utf-8 -*-
# v0.16-C 守住承诺（neon 拍板深度方案）：选项带承诺→上菜角标+开场提醒→验收→结算回扣
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = [0]
def rep(old, new):
    global src
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n[0] += 1

# 1) 六个决定选项挂承诺（数值零改动，纯反馈层）
rep("    a:{label:'当面付钱，留柜。', sub:'现金 −800 · 1/2 桌耐心紧', fb:'s04a',",
    "    a:{label:'当面付钱，留柜。', sub:'现金 −800 · 1/2 桌耐心紧', promise:{label:'1、2 号桌不掀桌', tables:[1,2], type:'nocomplaint', game:'g1'}, fb:'s04a',")
rep("    b:{label:'签字留柜，宴后结清。', sub:'宴后 −1,000 · 席面从容', fb:'s04b',",
    "    b:{label:'签字留柜，宴后结清。', sub:'宴后 −1,000 · 席面从容', promise:{label:'凉菜先上老太太的 6 号桌', tables:[6], type:'first', game:'g1'}, fb:'s04b',")
rep("    a:{label:'加价补货，照原菜单上。', sub:'现金 −700 · 原菜单不改 · 晚开工 8/10 桌要抢', fb:'s09a',",
    "    a:{label:'加价补货，照原菜单上。', sub:'现金 −700 · 原菜单不改 · 晚开工 8/10 桌要抢', promise:{label:'鱼先上 6 号主桌', tables:[6], type:'nocomplaint', game:'g2'}, fb:'s09a',")
rep("    b:{label:'换三道招牌菜。', sub:'现金 −400 · 早开工 · 换菜单老主顾未必认', fb:'s09b',",
    "    b:{label:'换三道招牌菜。', sub:'现金 −400 · 早开工 · 换菜单老主顾未必认', promise:{label:'招牌菜先给 6 号桌', tables:[6], type:'nocomplaint', game:'g2'}, fb:'s09b',")
rep("    a:{label:'给陈姐结清欠薪。', sub:'现金 −600 · 人手：陈姐归队', fb:'s14a',",
    "    a:{label:'给陈姐结清欠薪。', sub:'现金 −600 · 人手：陈姐归队', promise:{label:'热菜先走 1 号桌', tables:[1], type:'first', game:'g2'}, fb:'s14a',")
rep("    b:{label:'向十二桌赔等席钱。', sub:'每桌退 30 · 现金 −360 · 口碑：十二桌作证', fb:'s14b',",
    "    b:{label:'向十二桌赔等席钱。', sub:'每桌退 30 · 现金 −360 · 口碑：十二桌作证', promise:{label:'等最久的 10 号桌先上', tables:[10], type:'first', game:'g2'}, fb:'s14b',")
rep("    a:{label:'接单，现结三百六。', sub:'加 3 盘 · 每盘到账 120 · 出锅更挤', fb:'g2', extra:1,",
    "    a:{label:'接单，现结三百六。', sub:'加 3 盘 · 每盘到账 120 · 出锅更挤', promise:{label:'加菜三盘不压正席', tables:[3,5,11], type:'allserved', game:'g2'}, fb:'g2', extra:1,")

# 2) 选择时记录承诺（markPicked/choice apply 处统一挂）
rep("function markPicked(k){",
"""function addPromise(pr){
  if(!pr) return;
  S.promises = S.promises || [];
  S.promises = S.promises.filter(function(p){ return p.game !== pr.game; });
  S.promises.push({ label: pr.label, tables: pr.tables, type: pr.type, game: pr.game });
  save();
}

function markPicked(k){""")

# 3) serve() 记录首盘与已上桌
rep("""    SFX.drop(); vib(15);
    var name = card.querySelector('b').textContent;""",
"""    g.firstServe = g.firstServe || +td.dataset.t;
    g.servedTables = g.servedTables || {};
    g.servedTables[+td.dataset.t] = 1;
    SFX.drop(); vib(15);
    var name = card.querySelector('b').textContent;""")

# 4) gameSuccess/gameFail 里验收承诺
rep("function gameSuccess(){",
"""function settlePromises(key, g, success){
  (S.promises || []).forEach(function(pr){
    if(pr.game !== key || pr.done !== undefined) return;
    if(pr.type === 'first'){
      pr.done = !!(g && g.firstServe && pr.tables.indexOf(g.firstServe) >= 0);
    } else if(pr.type === 'nocomplaint'){
      pr.done = !!success && pr.tables.every(function(t){
        return g && g.servedTables && g.servedTables[t] && (S.complaints || []).indexOf(t) < 0;
      });
    } else if(pr.type === 'allserved'){
      pr.done = pr.tables.every(function(t){ return g && g.servedTables && g.servedTables[t]; });
    }
  });
  save();
}

function gameSuccess(){""")
rep("function gameFail(){",
"""function gameFail(){""")

# 5) renderGame：gameKey + 承诺桌角标 + 开场提醒
rep("""  var grid = wrap.querySelector('#mgGrid');
  var g = {def:def, left:def.time*10, served:0, sel:null, timer:null, combo:0, hov:null,
           batch:1, batchShown:0, pats:{}, patMax:{}, complained:{}};""",
"""  var grid = wrap.querySelector('#mgGrid');
  var g = {def:def, gameKey:nd.game, left:def.time*10, served:0, sel:null, timer:null, combo:0, hov:null,
           batch:1, batchShown:0, pats:{}, patMax:{}, complained:{}, firstServe:0, servedTables:{}};""")
rep("    if(isKey) td.classList.add('key');",
"""    if(isKey) td.classList.add('key');
    var prHit = (S.promises || []).some(function(pr){ return pr.game === nd.game && pr.tables.indexOf(t) >= 0 && pr.done === undefined; });
    if(prHit) td.classList.add('promise');""")
rep("""  stage.appendChild(wrap);

  var grid = wrap.querySelector('#mgGrid');""",
"""  stage.appendChild(wrap);
  var myPr = (S.promises || []).filter(function(pr){ return pr.game === nd.game && pr.done === undefined; })[0];
  if(myPr){ setTimeout(function(){ mgMsg('今晚的承诺：' + myPr.label); }, 700); }

  var grid = wrap.querySelector('#mgGrid');""")

# 6) 结算页回扣（今晚的承诺块）
rep("    '<div class=\"sh2\" style=\"font-size:11px\">'+tierWhy+'</div>'+",
"""    '<div class=\"sh2\" style=\"font-size:11px\">'+tierWhy+'</div>'+
    ((S.promises || []).length ? '<div class=\"prows\">' + S.promises.map(function(pr){
      return '<div class=\"prow ' + (pr.done ? 'ok' : 'no') + '\"><span class=\"pmark\">' + (pr.done ? '◆守住了' : '◇没守住') + '</span>' + escapeHtml(pr.label) +
        '<span class=\"ptail\">' + (pr.done ? '那桌客人临走，多看了一眼招牌。' : '有人低声嘀咕了一句，你听见了。') + '</span></div>';
    }).join('') + '</div>' + '" : '') + '""")

# 7) 选项 sub 渲染加承诺徽标
rep("""      var subTxt = escapeHtml(c.sub || '')
        .replace(/(−\\d[\\d,]*|＋\\d[\\d,]*|−?\\d[\\d,]*\\s*元|\\+\\d[\\d,]*)/g, '<b class="px">$1</b>');
      b.innerHTML = escapeHtml(c.label) + '<span class="sub">' + subTxt + '</span>';""",
"""      var subTxt = escapeHtml(c.sub || '')
        .replace(/(−\\d[\\d,]*|＋\\d[\\d,]*|−?\\d[\\d,]*\\s*元|\\+\\d[\\d,]*)/g, '<b class="px">$1</b>');
      var pmz = c.promise ? '<span class="pmz">诺：' + escapeHtml(c.promise.label) + '</span>' : '';
      b.innerHTML = escapeHtml(c.label) + '<span class="sub">' + subTxt + pmz + '</span>';""")

# 8) CSS：角标 / 承诺徽标 / 结算承诺行
rep("#delta .micon{",
""".mt{position:relative;}
.mt.promise{border-color:#C9933B;box-shadow:0 0 0 1.5px rgba(201,147,59,.6);}
.mt.promise::after{content:'诺';position:absolute;top:-5px;right:-5px;width:17px;height:17px;border-radius:50%;
  background:#C9933B;color:#FFFDF8;font-size:10px;font-weight:800;display:flex;align-items:center;justify-content:center;z-index:3;
  box-shadow:0 1px 4px rgba(120,80,10,.4);}
.btn .sub .pmz{display:inline-block;margin-left:6px;font-weight:700;font-size:12px;color:#8A5A0B;
  background:rgba(201,147,59,.16);border:1px solid rgba(201,147,59,.4);border-radius:5px;padding:0 5px;}
.prows{margin:10px 4px 0;padding:8px 10px;border:1px dashed rgba(201,147,59,.5);border-radius:8px;background:rgba(201,147,59,.06);}
.prow{font-size:12px;color:var(--ink);margin-bottom:4px;display:flex;align-items:baseline;gap:6px;flex-wrap:wrap;}
.prow .pmark{font-weight:800;font-size:11px;flex:0 0 auto;}
.prow.ok .pmark{color:#2E7D45;}
.prow.no .pmark{color:#B4552D;}
.prow .ptail{font-size:11px;color:var(--muted);flex:1 1 100%;}
#delta .micon{""")

open(path, "w", encoding="utf-8").write(src)
print("V16C PROMISE spots:", n[0])