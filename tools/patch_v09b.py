# -*- coding: utf-8 -*-
# v0.9b: 开局覆盖确认 + 清除进度按钮 + 保存提示
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
orig = src

def rep(old, new):
    global src
    if old not in src:
        print("!! MISS:", old[:70].replace("\n", " ")); return
    src = src.replace(old, new, 1)

# cover：今晚开店 有进度时确认；加清除进度按钮
rep("""  document.getElementById('cvStart').onclick = function(){
    cov.style.display='none';
    resetState();
    go('s00');
  };
  document.getElementById('cvMap').onclick = function(){ renderMap(); };""",
"""  document.getElementById('cvStart').onclick = function(){
    if(resumable){
      var cf = document.getElementById('confirm');
      cf.style.display='flex';
      cf.innerHTML = '<div class="card">'+
        '<div class="ct">重新开店？</div>'+
        '<div class="cd">进行中的进度会被覆盖。也可以先继续这一晚。</div>'+
        '<button class="btn ghost" id="owKeep" type="button">继续这一晚</button>'+
        '<button class="btn primary" id="owNew" type="button">重新开店</button>'+
      '</div>';
      document.getElementById('owKeep').onclick = function(){
        cf.style.display='none';
        cov.style.display='none';
        S = loadSave();
        curImg = 0;
        go(S.node);
      };
      document.getElementById('owNew').onclick = function(){
        cf.style.display='none';
        cov.style.display='none';
        resetState();
        go('s00');
      };
      return;
    }
    cov.style.display='none';
    resetState();
    go('s00');
  };
  document.getElementById('cvMap').onclick = function(){ renderMap(); };
  var cvClear = document.getElementById('cvClear');
  if(cvClear){
    cvClear.onclick = function(){
      var cf = document.getElementById('confirm');
      cf.style.display='flex';
      cf.innerHTML = '<div class="card">'+
        '<div class="ct">清除所有进度？</div>'+
        '<div class="cd">本局进度、已解锁路线、成就、分支树收集，全部清空。此操作不可恢复。</div>'+
        '<button class="btn ghost" id="clNo" type="button">先不了</button>'+
        '<button class="btn primary" id="clYes" type="button">全部清除</button>'+
      '</div>';
      document.getElementById('clNo').onclick = function(){ cf.style.display='none'; };
      document.getElementById('clYes').onclick = function(){
        cf.style.display='none';
        ['ot_save','ot_routes','ot_ach','ot_tree'].forEach(function(k){
          try{ localStorage.removeItem(k); }catch(e){}
        });
        resetState();
        renderCover();
        cov.style.display='flex';
      };
    };
  }""")

rep("""      (resumable ? '<button class="btn ghost" id="cvResume" type="button">继续这一晚</button>' : '')+
      '<button class="btn primary" id="cvStart" type="button">今晚开店</button>'+
      '<button class="btn ghost" id="cvMap" type="button" style="margin-top:8px;padding:8px 16px;box-shadow:none;">分支树</button>'+""",
"""      (resumable ? '<button class="btn ghost" id="cvResume" type="button">继续这一晚</button>' : '')+
      '<button class="btn primary" id="cvStart" type="button">今晚开店</button>'+
      '<button class="btn ghost" id="cvMap" type="button" style="margin-top:8px;padding:8px 16px;box-shadow:none;">分支树</button>'+
      '<button class="btn ghost" id="cvClear" type="button" style="margin-top:6px;padding:6px 16px;box-shadow:none;font-size:13px;">清除进度</button>'+""")

# 保存微提示：HUD 剧情线值闪绿
rep("""function go(id){ S.node = id; save(); render(); }""",
"""function go(id){ S.node = id; save(); saveTick(); render(); }
var _lastTick = 0;
function saveTick(){
  var now = Date.now();
  if(now - _lastTick < 2500) return;
  _lastTick = now;
  var el = document.getElementById('hMap');
  if(!el) return;
  el.classList.remove('saved');
  void el.offsetWidth;
  el.classList.add('saved');
}""")

rep("""#hudMap .v{color:var(--accent);}""",
"""#hudMap .v{color:var(--accent);}
#hudMap .v.saved{animation:savedflash 1.1s ease;}
@keyframes savedflash{0%{color:#5A7D5A;opacity:1;}100%{color:var(--accent);opacity:1;}}""")

if src != orig:
    open(path, "w", encoding="utf-8").write(src)
    print("V09B WROTE OK")
else:
    print("NO CHANGES")
