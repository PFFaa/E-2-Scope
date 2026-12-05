"""Generate bench pages from actual board list; validate all populated/remote pins and W1..W56."""
import sys
sys.dont_write_bytecode=True
from core import *
import assembly_blocks,harness_blocks,bench_blocks
from xml.etree import ElementTree as ET

def custom(i,items):
    p=pages[i-1]
    (ROOT/p['art']).write_text(svg(p['title'],items),encoding="utf-8")

# Front / back, with physical left-right mirror shown explicitly.
title=pages[6]['title']
a=[text(16,31,title,20,bold=True)]
a.extend([rect(19,54,300,208,"#ecdfc5","#a58b65",8),rect(335,54,296,208,"#cb9c66","#926b3e",8),
          text(167,78,"顶面 · 方格",18,"middle",INK,True),text(484,78,"底面 · 整片铜地",18,"middle",INK,True)])
for j in range(-8,5):
    for i in range(41):a.append(rect(43+i*6.15-2.4,167+j*6.15-2.4,4.8,4.8,"#d5ae78","#b39366",.4,.35))
for x,name in [(43,"G1"),(166,"G0"),(289,"G2"),(360,"G2"),(483,"G0"),(606,"G1")]:
    a.append(circle(x,167,4,"white",TEAL,2));a.append(text(x,222,name,15,"middle",TEAL,True))
a.extend([circle(159.85,123.95,3,RED),line(161,122,185,108,RED,1.5),text(186,109,"V0 (−1,−7)",12,color=RED,bold=True)])
a.append(text(167,249,"−20 格   ←   0   →   +20 格",15,"middle"));a.append(text(483,249,"+20 格   ←   0   →   −20 格",15,"middle"))
a.append(text(325,292,"沿竖轴像翻书一样翻；上边始终向上。",16,"middle",BLUE,True))
a.append(text(325,322,"普通孔没有导电孔壁，铜线穿过后上下各焊一次。",16,"middle"))
custom(7,a)

# A differential wiring form of DPDT: open throw is explicitly separate.
for i in (53,):
    title=pages[i-1]['title']
    a=[fit(17,35,title,610,22,bold=True),text(17,62,"焊片侧示意。真实开关先用通断档找到这两列，再贴标签。",15)]
    for k,(x,caption) in enumerate([(187,"A 刀 · 模拟"),(459,"B 刀 · 读档")]):
        a.append(rect(x-102,86,204,186,"#e4e8df","#7f9188",9))
        a.append(text(x,109,caption,17,"middle",INK,True))
        for yy,lbl in [(143,"小档通脚"),(180,"中脚"),(222,"宽档通脚")]:
            a.append(circle(x-42,yy,9,"#d0c7aa","#756c50",2));a.append(text(x-16,yy+5,lbl,15))
        a.append(line(x-52,180,x-52,143,TEAL,4))
    a.extend([text(325,296,"绿线表示当前拨到「小」时中脚与小档脚接通。",16,"middle",TEAL,True),
              text(325,322,"拨向另一端应改为中脚与宽档脚通；两刀之间一直不通。",15,"middle")])
    custom(i,a)

# Enlarged cutaway of the two-ended leadless 0805 and a tack sequence.
title=pages[1]['title']
a=[fit(17,34,title,610,22,bold=True),text(17,61,"侧视放大 · 铜格是板上的方片，银帽是元件的两只脚。",15)]
for i,(x,cap) in enumerate([(29,"一格预上薄锡"),(236,"夹住中间，熔锡定位"),(440,"另一端再焊牢")]):
    a.append(rect(x,107,178,122,"white","#c8d5cd",7));a.append(rect(x+13,202,150,8,"#9e7c51"))
    a.append(rect(x+32,194,41,8,"#cea76f"));a.append(rect(x+88,194,41,8,"#cea76f"))
    if i==0:a.append(path(f"M{x+37} 194 q14 -14 29 0 Z","#9aaead",INK,1))
    else:
        a.append(rect(x+47,173,68,20,"#4f5850",r=2))
        a.append(rect(x+47,173,13,20,"#bfcac8"));a.append(rect(x+102,173,13,20,"#bfcac8"))
        a.append(path(f"M{x+37} 194 q8 -4 11 -14 l4 14 Z","#a0b4b2",INK,1))
        if i==2:a.append(path(f"M{x+110} 194 l3 -14 q4 9 13 14 Z","#a0b4b2",INK,1))
        else:a.append(path(f"M{x+122} 119 l-43 52 M{x+112} 117 l-44 54","none","#7d8e91",3))
    a.append(fit(x+87,259,cap,184,15,"middle",COL[i],True))
a.append(text(325,317,"每个银帽只压自己的铜格，两只铜格中间留出缝。",16,"middle"))
custom(2,a)

# Keep the two supply probes and the disconnected ADC leads explicit on the drawings.
title=pages[69]['title']
a=[fit(16,30,title,615,22,bold=True),text(16,56,"断开台源、信号和 USB 后查跳帽；先单独给主板上电测量。",15)]
a.extend([rect(16,78,211,187,"#e1ebe1","#a7bab0",7),text(31,106,"JP5 · 认板上针号",16,bold=True)])
for i in range(3):
    x=67+39*i;a.extend([circle(x,144,7,"#baaa72",INK,1),text(x,177,str(i+1),15,"middle")])
a.extend([rect(54,129,66,29,"#32463d",r=4),text(85,148,"3V3",14,"middle","white",True),
          text(31,203,"1–2 跨帽 = 3.3 V",16,color=TEAL,bold=True),text(31,238,"JP4（IDD）也要有帽",15),
          rect(241,78,391,187,"white","#b9c9c0",7),text(254,106,"直流 V 档 · 黑笔固定 CN10-3",16,bold=True)])
for i,(pin,meaning) in enumerate([("CN10-1","VDDA，模拟电源"),("CN7-6","VREFP，参考电压")]):
    y=145+i*43;a.extend([circle(267,y,5,RED),line(274,y,318,y,RED,3),text(326,y+5,pin,16,color=RED,bold=True),text(415,y+5,meaning,15)])
a.extend([text(255,238,"两处都应约 3.3 V，写下实读数。",16,color=TEAL,bold=True),
          text(324,292,"接前端供电后再量一遍，取较低的实测电压作为上限。",16,"middle",INK,True),
          text(324,320,"两根 ADC 信号线始终在插座外。约 1.8 V 或 0 V 时停。",15,"middle",RED)])
custom(70,a)
title=pages[70]['title']
a=[fit(16,30,title,615,22,bold=True),text(17,57,"悬空线头接参考示波器，探头地夹接板地，直流耦合。",15),
   rect(18,78,367,185,"#1a353b",r=6)]
for y in (116,154,192,230): a.append(line(34,y,363,y,"#486368",.7))
a.extend([line(35,112,359,112,"#e5bc70",1.8,"5 3"),line(35,234,359,234,"#e5bc70",1.8,"5 3"),
          path("M37 172 C52 127 65 127 80 172 S108 217 123 172 S152 127 167 172 S197 217 212 172 S241 127 256 172 S284 217 299 172 S328 127 343 172","none","#9be5b5",2.5),
          text(37,102,"上限 = VDDA 与 VREFP 实读中较低者",13,color="#ffe9aa"),
          text(39,254,"下限 = 0 V",14,color="#ffe9aa"),
          text(403,108,"两路各测三组",16,bold=True),text(403,143,"宽档 · 5.00 Vpp",15),text(403,173,"小档 · 50 mVpp",15),text(403,203,"小档 · 100 mVpp",15),
          text(403,247,"先降输入，再切小档。",14,color=TEAL),
          text(325,292,"最低值大于 0 V，最高值低于实测上限，再关信号和主板电源。",15,"middle",INK,True),
          text(325,322,"灯灭后才插 PA6 / PB1，信号源保持关闭，再给主板上电。",15,"middle",RED)])
custom(71,a)

assert len(covered_wires)==len(set(covered_wires))==56 and sorted(covered_wires)==list(range(1,57))
assert covered_pins=={refkey(r) for r in pins},set(refkey(r) for r in pins)-covered_pins
assert len(pages)%6==0
for i,p in enumerate(pages,1):
    assert p['gate']==(i%6==0) and p['role'] in ('A','B','C','AB','AC','BC','ABC')
    tree=ET.parse(ROOT/p['art']);assert tree.getroot().get('viewBox')=='0 0 650 350'
    assert all(p[k] for k in ('title','lead','steps','ok','fix','art','role'))
assert len({p['art'] for p in pages})==len(pages)
out=ROOT/'pages.json';tmp=ROOT/'pages.building';tmp.write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(out)
print(len(pages),"pages,",len(pins),"pins,",len(covered_wires),"jumpers; per member", {k:sum(k in p['role'] for p in pages) for k in "ABC"})

