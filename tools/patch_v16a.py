# -*- coding: utf-8 -*-
# v0.16-A 首页：店门夜景主图 + 门缝灯亮叙事 + 按钮统一 350×48 + 印章压图角
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) renderCover 重排
rep("""  cov.innerHTML =
    '<div class="cv-top">'+
      '<div class="signboard">'+
        '<div class="lamp"></div>'+
        '<span class="pillar l"></span><span class="pillar r"></span>'+
        '<h1>这家店<br>今晚不关门</h1>'+
        '<div class="chop">回春<br>楼印</div>'+
      '</div>'+
      '<div class="sub">第一夜 · 十二桌</div>'+
      '<div class="receipt">'+
        '<div class="rt">收 条</div>'+
        '今收到寿宴十二桌全款。<br>'+
        '此据。<br>'+
        '<div class="rs"><span>回春楼 · 收讫</span><span>三十年前 立</span></div>'+
      '</div>'+
      '<div class="pitch">全城都等你关门。<br>你偏要今晚把店开起来。</div>'+
    '</div>'+
    '<div class="cbtns">'+
      (resumable ? '<button class="btn ghost" id="cvResume" type="button">继续这一晚</button>' : '')+
      '<button class="btn primary" id="cvStart" type="button">今晚开店</button>'+
      '<button class="btn ghost" id="cvMap" type="button" style="margin-top:8px;padding:8px 16px;box-shadow:none;">剧情图鉴</button>'+
      '<button id="cvClear" type="button" style="display:block;margin:12px auto 0;background:none;border:none;color:#B49B6C;font-size:11px;letter-spacing:1px;text-decoration:underline;font-family:inherit;">清除进度</button>'+
      '<div class="meta">单机短篇 · 约 6 分钟 · 进度自动保存</div>'+
    '</div>';""",
"""  cov.innerHTML =
    '<div class="cv-top">'+
      '<div class="signboard">'+
        '<div class="lamp"></div>'+
        '<span class="pillar l"></span><span class="pillar r"></span>'+
        '<h1>这家店<br>今晚不关门</h1>'+
      '</div>'+
      '<div class="sub">第一夜 · 十二桌</div>'+
      '<div class="doorwrap">'+
        '<img class="door" src="{{DOOR}}" alt="回春楼店门">'+
        '<div class="doorlight"></div>'+
        '<div class="chop">回春<br>楼印</div>'+
      '</div>'+
      '<div class="receipt">'+
        '<div class="rline">全城都等你关门。你偏要今晚把店开起来。</div>'+
        '<div class="rt">收 条</div>'+
        '今收到寿宴十二桌全款。此据。'+
        '<div class="rs"><span>回春楼 · 收讫</span><span>三十年前 立</span></div>'+
      '</div>'+
    '</div>'+
    '<div class="cbtns">'+
      (resumable
        ? '<button class="btn primary" id="cvResume" type="button">继续这一晚</button>'+
          '<button class="btn ghost" id="cvStart" type="button" style="margin-top:8px;">今晚开店</button>'
        : '<button class="btn primary" id="cvStart" type="button">今晚开店</button>')+
      '<button class="btn ghost" id="cvMap" type="button" style="margin-top:8px;box-shadow:none;">剧情图鉴</button>'+
      '<button id="cvClear" type="button">清除进度</button>'+
      '<div class="meta">单机短篇 · 约 6 分钟 · 进度自动保存</div>'+
    '</div>';""")

# 2) CSS：doorwrap / doorlight / chop 移位 / 收条压图 / pitch 删除后样式 / 按钮统一 / cvClear
rep("#cover .sub{",
"""#cover .doorwrap{position:relative;width:350px;max-width:92vw;height:276px;margin:12px auto 0;
  border:1px solid rgba(201,147,59,.6);border-radius:8px;overflow:hidden;background:#2E2A24;}
#cover .doorwrap .door{width:100%;height:100%;object-fit:cover;display:block;}
#cover .doorlight{position:absolute;top:0;bottom:0;left:54%;width:38px;pointer-events:none;
  background:linear-gradient(90deg,transparent,rgba(255,214,140,.5),rgba(255,241,205,.8),rgba(255,214,140,.5),transparent);
  filter:blur(3px);opacity:0;animation:doorGlow 1.8s .35s ease-out forwards;}
@keyframes doorGlow{0%{opacity:0}16%{opacity:.95}26%{opacity:.25}38%{opacity:1}100%{opacity:.85}}
#cover .chop{position:absolute;top:8px;right:8px;width:44px;height:44px;border:2px solid rgba(178,60,45,.75);
  border-radius:6px;color:#B23C2D;font-family:'Kaiti SC','STKaiti','KaiTi',serif;font-weight:800;
  font-size:12px;line-height:1.25;display:flex;align-items:center;justify-content:center;text-align:center;
  transform:rotate(6deg);background:rgba(255,249,240,.82);box-shadow:0 2px 8px rgba(60,20,10,.35);}
#cover .receipt{position:relative;z-index:2;width:302px;max-width:84vw;margin:-24px auto 0;
  background:#F7EEDD;border:1px solid #D9C9A5;border-radius:8px;padding:9px 13px 8px;
  box-shadow:0 8px 22px rgba(60,40,20,.24);}
#cover .receipt .rline{color:#B4552D;font-size:15px;font-weight:800;letter-spacing:.5px;margin-bottom:5px;text-align:center;}
#cover .cbtns .btn{width:350px;max-width:92vw;height:48px;font-size:16px;border-radius:8px;
  display:flex;align-items:center;justify-content:center;transition:transform .1s;}
#cover .cbtns .btn:active{transform:translateY(1px);}
#cover #cvClear{width:350px;max-width:92vw;height:48px;margin:2px auto 0;background:none;border:none;
  color:#B49B6C;font-size:13px;letter-spacing:2px;font-family:inherit;border-radius:8px;transition:transform .1s;}
#cover #cvClear:active{transform:translateY(1px);}
#cover .sub{""")
open(path, "w", encoding="utf-8").write(src)
print("V16A COVER spots:", n)
