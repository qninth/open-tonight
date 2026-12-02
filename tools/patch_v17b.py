# -*- coding: utf-8 -*-
# v0.17-B 数值膨胀（C）：寿宴4,000+定金6,000+满堂彩900 → 期末全线破万；结算破万 finale
path = r"C:\Users\15\work\open-tonight\src\index.html"
src = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global src, n
    assert old in src, "MISS:" + old[:70]
    src = src.replace(old, new, 1); n += 1

# 1) s31：寿宴正账 4,000（打赏与定金另计）
rep("onEnter:function(){ gain(4800,'十二桌寿宴到账','阿禾「十、十二桌，齐！」'); }, lines:[",
    "onEnter:function(){ gain(4000,'十二桌寿宴到账','阿禾「十、十二桌，齐！」'); }, lines:[")
rep("{t:'到账声响，+4,800。'}", "{t:'到账声响，+4,000。'}")

# 2) s35：厂里当场付包桌定金 6,000（破万的关键）
rep("""  s35:{img:3, lines:[
    {t:'厂里采购把试供单放在柜上。'},
    {t:'单上的「24」划掉，改成：一百二十份。'},
    {t:'验收那一栏，印着一个名字——许立春。'},
    {sp:'厂里采购', t:'"今早采购，还把你家划掉过。明早五点半，按许立春的规矩来验。"'}
  ], btn:'翻开今晚的账 →', next:'settle'},""",
"""  s35:{img:3, onEnter:function(){ gain(6000,'喜宴包桌定金','厂里「十二桌喜宴，先付定金。」'); }, lines:[
    {t:'厂里采购把试供单放在柜上。'},
    {t:'单上的「24」划掉，改成：一百二十份。'},
    {t:'定金已到账：+6,000。'},
    {t:'验收那一栏，印着一个名字——许立春。'},
    {sp:'厂里采购', t:'"按许立春的规矩来验。这店，我们认了。"'}
  ], btn:'翻开今晚的账 →', next:'settle'},""")

# 3) 结算破万 finale：金光+满堂举杯字
rep("""    markEnding('normal');""",
"""    if(S.cash >= 10000){
      setTimeout(function(){
        finaleGlow('in');
        SFX.rise(); SFX.applause();
        var toast = document.createElement('div');
        toast.className = 'bigamt in finale skip-proof';
        toast.textContent = '今晚流水破万';
        toast.style.left = (window.innerWidth / 2) + 'px';
        toast.style.top = (window.innerHeight * 0.3) + 'px';
        toast.style.setProperty('--tx', '0px');
        toast.style.setProperty('--ty', '40px');
        document.body.appendChild(toast);
        setTimeout(function(){ toast.remove(); }, 1600);
      }, 700);
    }
    markEnding('normal');""")

# 4) b10 钩子文案对齐（新账面口径）
rep("'<div><b>+960</b><span>介绍费</span></div>'+",
    "'<div><b>+6000</b><span>包桌定金</span></div>+'")

open(path, "w", encoding="utf-8").write(src)
print("V17B NUMBERS spots:", n)
