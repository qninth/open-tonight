# -*- coding: utf-8 -*-
# v0.18 续：闪回样式 + 拆迁通知组件 + 后续屏改写 + ORDER
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) 债主 s02 台词加"还账+寿酒"关系
rep("{sp:'债主', t:'\"封条贴上柜门了。今晚结不清，明早柜子归我。\"'}",
    "{sp:'债主', t:'\"寿酒是她的，欠账是你们店的。收条你收好——我这笔账，只认章。\"'}")

# 2) s13 陈姐把"最后一席"压到决定上
rep("""  s13:{img:6, lines:[
    {t:'最早到的那桌，把根联立在桌上。'},
    {sp:'那桌客人', t:'\"我们从五点，等到现在。\"'},
    {t:'老太太把十二张桌牌往桌边一推。'},
    {sp:'老太太', t:'\"钱有人认。我们十二桌的菜呢？谁认？\"'},
    {t:'她扶住桌牌，把那张收条压回桌角。'}
  ], btn:'继续'},""",
"""  s13:{img:6, lines:[
    {t:'最早到的那桌，把根联立在桌上。'},
    {sp:'陈姐', t:'\"你师傅欠我六百。明早钥匙一交，我上哪儿找你？\"'},
    {t:'前排桌已坐了街坊，隔壁桌停了筷子。'},
    {sp:'老太太', t:'\"钱有人认。我们十二桌的菜呢？谁认？\"'}
  ], btn:'继续'},""")

# 3) s35 结尾回扣"老街的名字"
rep("{t:'盒饭定金先到账：+6,000。'}",
    "{t:'盒饭定金先到账：+6,000。订单上还写着老街那个名字：回春楼。'}")

# 4) ORDER 插入闪回
rep("var ORDER = ['s00','s01','s02',",
    "var ORDER = ['s00p1','s00p2','s00p3','s00','s01','s02',")

# 5) 闪回视觉：sepia + 1988 角标（render 时给 stage 加类）
rep("""  stage.innerHTML = '';
  if(nd.hero){""",
"""  stage.innerHTML = '';
  stage.classList.toggle('fb', nd.fb === '1988');
  if(nd.hero){""")
rep("#delta .micon{",
"""#stage.fb::before{content:'';position:absolute;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(ellipse at center, transparent 45%, rgba(120,80,30,.35) 100%);mix-blend-mode:multiply;}
#stage.fb .scene{filter:sepia(.55) contrast(1.05) brightness(1.02);}
#stage.fb::after{content:'1988';position:absolute;top:10px;left:12px;z-index:2;font-size:12px;letter-spacing:3px;
  color:#8A5A0B;background:rgba(255,249,240,.8);border:1px solid rgba(201,147,59,.55);border-radius:4px;padding:1px 7px;font-weight:800;}
#delta .micon{""")

# 6) 拆迁通知卡（复用 slipbox 层）
rep("""function hideSlip(){""",
"""function showNotice(){
  var box = document.getElementById('slipbox');
  if(!box) return;
  box.innerHTML = '<div class="slip notice"><div class="slip-h">老街改造 · 交接通知</div>'+
    '<div class="slip-row"><span>沿街商户</span><span>限期交接</span></div>'+
    '<div class="slip-row"><span>时限</span><span>明早八点</span></div>'+
    '<div class="notice-big">集中交钥匙</div>'+
    '<div class="slip-row" style="margin:6px 0 0;font-size:10px;color:#9A8A6A">街道办事处 · 盖红章</div></div>';
  box.classList.add('on');
  setTimeout(function(){ box.classList.remove('on'); box.innerHTML = ''; }, 2600);
}
function hideSlip(){""")
rep(".slip-foot.rev .slip-thumb{transform:translateX(calc(100% + 8px));}",
""".slip-foot.rev .slip-thumb{transform:translateX(calc(100% + 8px));}
.slip.notice{border-color:#B4552D;transform:rotate(1.2deg);}
.slip.notice .notice-big{font-size:16px;font-weight:900;color:#A23414;text-align:center;letter-spacing:4px;margin:6px 0;padding:4px 0;border-top:1px dashed #D9C9A5;border-bottom:1px dashed #D9C9A5;}""")

open(path, "w", encoding="utf-8").write(src)
print("V18 STEP2", n)
