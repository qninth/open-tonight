# -*- coding: utf-8 -*-
# v0.17-C 修：s30 台词按对峙战绩差分 / 承诺未守原因 / 结算口碑构成口径
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) s30 台词按战绩差分（3/2/≤1 三档），并保留赏钱 gain
rep("""    }, lines:[
    {t:'老太太端起寿碗，接着喝汤。'},
    {sp:'老太太', t:'"三打都打在点上。赏你的——九百，长长久久。"'},
    {t:'刘顺把露过字的底栏折进纸里，拇指沿折缝压了两遍。'},
    {t:'他贴着墙走出去。十二桌，一把椅子也没挪。'}
  ], btn:'继续'},""",
"""    }, linesFn:function(){
    var h = duelHits();
    var praise = h === 3 ? {sp:'老太太', t:'"三打都打在点上。赏你的——九百，长长久久。"'}
      : (h === 2 ? {sp:'老太太', t:'"两打见血，手还是抖了一下。赏你四百。"'}
        : {sp:'老太太', t:'"打得散。钱不赏，席还得开。"'});
    return [
      {t:'老太太端起寿碗，接着喝汤。'},
      praise,
      {t:'刘顺把露过字的底栏折进纸里，拇指沿折缝压了两遍。'},
      {t:'他贴着墙走出去。十二桌，一把椅子也没挪。'}
    ];
  }, btn:'继续'},""")

# 2) 承诺未守记录原因
rep("""    } else if(pr.type === 'nocomplaint'){
      pr.done = !!success && pr.tables.every(function(t){
        return g && g.servedTables && g.servedTables[t] && (S.complaints || []).indexOf(t) < 0;
      });
    } else if(pr.type === 'allserved'){
      pr.done = pr.tables.every(function(t){ return g && g.servedTables && g.servedTables[t]; });
    }""",
"""    } else if(pr.type === 'nocomplaint'){
      pr.done = !!success && pr.tables.every(function(t){
        return g && g.servedTables && g.servedTables[t] && (S.complaints || []).indexOf(t) < 0;
      });
      if(!pr.done){
        var bad = pr.tables.filter(function(t){
          return !(g && g.servedTables && g.servedTables[t]) || (S.complaints || []).indexOf(t) >= 0;
        });
        pr.why = bad.length ? bad.map(function(t){ return t + ' 号桌没等到'; }).join('，') : '盘子没端稳';
      }
    } else if(pr.type === 'allserved'){
      pr.done = pr.tables.every(function(t){ return g && g.servedTables && g.servedTables[t]; });
      if(!pr.done){ pr.why = '加菜有盘没上'; }
    }""")
rep("""    if(pr.type === 'first'){
      pr.done = !!(g && g.firstServe && pr.tables.indexOf(g.firstServe) >= 0);
    }""",
"""    if(pr.type === 'first'){
      pr.done = !!(g && g.firstServe && pr.tables.indexOf(g.firstServe) >= 0);
      if(!pr.done && g && g.firstServe){ pr.why = '首盘先上了 ' + g.firstServe + ' 号桌'; }
    }""")

# 3) 结算：承诺行用 why；口碑口径一行
rep("'<span class=\"ptail\">' + (pr.done ? '那桌客人临走，多看了一眼招牌。' : '有人低声嘀咕了一句，你听见了。') + '</span></div>';",
    "'<span class=\"ptail\">' + (pr.done ? '那桌客人临走，多看了一眼招牌。' : (pr.why || '有人低声嘀咕了一句，你听见了。')) + '</span></div>';")
rep("'<div class=\"sh2\">第一夜 · 十二桌 · 口碑 '+S.rep+' / 4</div>'+",
    "'<div class=\"sh2\">第一夜 · 十二桌 · 口碑 '+S.rep+' / 4（'+(S.flags.menuSign ? '招牌菜 2' : '原菜单 3')+(S.flags.refund ? ' + 退款 1' : '')+((S.complaints || []).length ? ' − 投诉 '+(S.complaints||[]).length : '')+'）</div>'+")

open(path, "w", encoding="utf-8").write(src)
print("V17C FIXES:", n)
