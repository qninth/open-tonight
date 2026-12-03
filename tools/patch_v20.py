# -*- coding: utf-8 -*-
# v0.20 首页重排：全屏夜景 + scrim + 标题压图 + 单 CTA（Florence 式封面）
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) renderCover 重写（全屏图版式，保留四个按钮 id）
start = src.index("function renderCover(){")
end = src.index("function showDealConfirm(")
old_block = src[start:end]
new_block = """function renderCover(){
  var cov = document.getElementById('cover');
  cov.style.display='flex';
  var sv = loadSave();
  var resumable = sv && sv.node !== 'cover';
  cov.innerHTML =
    '<div class="nightbg"><img src="{{NIGHT}}" alt="回春楼夜街"></div>'+
    '<div class="cv-scrim-top"></div>'+
    '<div class="cv-scrim-bottom"></div>'+
    '<div class="cv-glow" id="cvGlow"></div>'+
    '<div class="cv-title">'+
      '<h1>这家店<br>今晚不关门</h1>'+
      '<div class="cv-sub">第一夜 · 十二桌</div>'+
    '</div>'+
    '<div class="cv-acts">'+
      (resumable
        ? '<button class="btn cvbtn primary" id="cvResume" type="button">继续这一晚</button>'+
          '<button class="btn cvbtn ghost" id="cvStart" type="button" style="margin-top:10px;">今晚开店</button>'
        : '<button class="btn cvbtn primary" id="cvStart" type="button">今晚开店</button>')+
      '<button id="cvMap" type="button">剧情图鉴</button>'+
      '<div class="cv-foot">'+
        '<span>单机短篇 · 约 6 分钟</span>'+
        '<button id="cvClear" type="button">清除进度</button>'+
      '</div>'+
    '</div>';
  document.getElementById('cvStart').onclick = function(){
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
        startNewGame();
      };
      return;
    }
    cov.style.display='none';
    startNewGame();
  };
  if(resumable){
    document.getElementById('cvResume').onclick = function(){
      cov.style.display='none';
      S = loadSave();
      curImg = 0;
      go(S.node);
    };
  }
  document.getElementById('cvMap').onclick = function(){ renderMap(); };
  document.getElementById('cvClear').onclick = function(){
    var cf = document.getElementById('confirm');
    cf.style.display='flex';
    cf.innerHTML = '<div class="card">'+
      '<div class="ct">清除进度？</div>'+
      '<div class="cd">所有路线、结局、成就都会清空。</div>'+
      '<button class="btn ghost" id="clNo" type="button">先不了</button>'+
      '<button class="btn dangerbtn" id="clYes" type="button">清除</button>'+
    '</div>';
    document.getElementById('clNo').onclick = function(){ cf.style.display='none'; };
    document.getElementById('clYes').onclick = function(){
      cf.style.display='none';
      try{ localStorage.removeItem('ot_save'); localStorage.removeItem('ot_routes'); localStorage.removeItem('ot_ach'); localStorage.removeItem('ot_tree'); }catch(e){}
      renderCover();
    };
  };
}

function startNewGame(){
  var glow = document.getElementById('cvGlow');
  if(glow && !FAST){
    glow.classList.add('on');
    setTimeout(function(){ resetState(); showPromiseIntro(function(){ go('s00p1'); }); }, 240);
  } else {
    resetState();
    showPromiseIntro(function(){ go('s00p1'); });
  }
}

"""
src = src[:start] + new_block + src[end:]

open(path, "w", encoding="utf-8").write(src)
print("COVER v2 WROTE, removed", len(old_block), "chars")
