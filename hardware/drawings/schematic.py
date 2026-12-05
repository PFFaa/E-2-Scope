"""Draw two signal sheets and the common supply / interconnect sheet as editable SVGs."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT=Path(__file__).resolve().parent
INK="#263d49"
WIRE="#216d74"

class Sheet:
    def __init__(self,title,subtitle):
        self.body=['<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="770" viewBox="0 0 1190 770" font-family="Microsoft YaHei,Arial,sans-serif"><rect width="1190" height="770" fill="white"/>']
        self.text(34,40,title,26)
        self.text(34,70,subtitle,16)
        self.path([(34,84),(1155,84)],"#99b5b7")
    def text(self,x,y,s,size=17,anchor="start"):
        self.body.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{INK}">{escape(s)}</text>')
    def path(self,pts,color=WIRE):
        self.body.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+f'" fill="none" stroke="{color}" stroke-width="2.5"/>')
    def dot(self,x,y):
        self.body.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{WIRE}"/>')
    def cap(self,x,y,label):
        self.path([(x-40,y),(x-5,y)]);self.path([(x+5,y),(x+40,y)])
        for dx in [-5,5]:self.path([(x+dx,y-10),(x+dx,y+10)],INK)
        self.text(x,y-18,label,14,"middle")
    def res(self,x,y,label):
        self.path([(x-45,y),(x-22,y)]);self.path([(x+22,y),(x+45,y)])
        self.body.append(f'<rect x="{x-22}" y="{y-7}" width="44" height="14" stroke="{INK}" stroke-width="2.3" fill="white"/>')
        self.text(x,y-15,label,14,"middle")
    def amp(self,x,y,label,pins,top="+"):
        self.body.append(f'<polygon points="{x},{y-48} {x},{y+48} {x+97},{y}" stroke="{INK}" fill="#e8f2f3" stroke-width="2.3"/>')
        self.text(x+7,y-18,top);self.text(x+7,y+29,"−" if top=="+" else "+")
        self.text(x+43,y+5,label,14,"middle")
        for ty,pin in [(y-27,pins[0]),(y+37,pins[1])]:self.text(x-10,ty,pin,12,"end")
        self.text(x+96,y-8,pins[2],12)
    def panel(self,x,y,w,h,heading,lines):
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#f4f7f6" stroke="#aac1bf"/>')
        self.text(x+15,y+30,heading,18)
        for i,line in enumerate(lines):self.text(x+15,y+58+i*23,line,15)
    def write(self,name):
        (OUT/name).write_text(''.join(self.body)+"</svg>",encoding="utf-8")

for n in (1,2):
    s=Sheet(f"信号原理图   /   CH{n}", "导线相交处有圆点才相连；相同网络名相连。标注的数字是器件顶视引脚号。电压均以 GND 为参考。")
    s.text(35,299,f"J{n} 中心");s.path([(35,330),(65,330)])
    s.res(110,330,f"R{n}1 120 kΩ");s.path([(155,330),(291,330)])
    s.dot(205,330);s.text(199,357,f"C{n}_SUM",13)
    s.amp(291,352,f"U{n}A",("2","3","1"),"−")
    s.path([(34,374),(291,374)]);s.text(38,398,"REF132   U3.1")
    s.path([(388,352),(430,352),(430,250),(365,250)])
    s.res(320,250,f"R{n}2 30.1 kΩ");s.path([(275,250),(205,250),(205,330)])
    s.path([(205,250),(205,175),(280,175)]);s.cap(320,175,f"C{n}1 2.2 pF");s.path([(360,175),(430,175),(430,250)])
    s.dot(205,250);s.dot(430,250);s.dot(430,352)
    s.path([(430,352),(506,352),(506,330),(590,330)])
    s.text(446,382,f"C{n}_FIRST",14)
    s.amp(590,352,f"U{n}B",("5","6","7"),"+")
    s.path([(687,352),(741,352),(741,449),(690,449)])
    s.res(645,449,f"R{n}3 909 Ω");s.path([(600,449),(555,449),(555,374),(590,374)])
    s.dot(555,449);s.dot(741,352)
    s.path([(555,449),(555,503),(504,503)])
    s.res(459,503,f"R{n}4 100 Ω");s.path([(414,503),(385,503)])
    s.dot(385,503);s.text(382,526,f"SW{n}.A中",14,"middle")
    s.path([(385,503),(355,484)]);s.dot(347,481);s.dot(347,515)
    s.path([(347,481),(275,481)]);s.text(199,485,"REF165");s.text(343,465,"小",14);s.text(274,534,"宽 · 留空",14)
    s.path([(741,352),(760,352)]);s.res(805,352,f"R{n}5 33 Ω")
    s.path([(850,352),(1052,352)]);s.text(1050,340,"PA6" if n==1 else "PB1",18,"end")
    s.text(1050,382,"CN7-12" if n==1 else "CN9-7",15,"end")
    s.dot(920,352);s.path([(920,352),(920,415)]);s.path([(905,415),(935,415)],INK);s.path([(905,422),(935,422)],INK)
    s.path([(920,422),(920,455),(944,455)]);s.text(949,460,"GND")
    s.text(944,422,f"C{n}2 47 pF",15)
    s.text(852,480,"电容贴在 ADC 插头端",14)
    s.panel(35,570,388,152,f"D{n}   BAS70-04 / 输入钳位",["1（A1）接 GND；3（K1/A2）接 SUM。","2（K2）接 3V3。两只内部二极管方向：","GND →| SUM →| 3V3。BNC 壳接 GND。"])
    s.panel(438,570,327,152,f"U{n} 供电与 C{n}3",["8 脚接 3V3，4 脚接 GND。","100 nF 贴在 8 脚旁至本地地。","REF132 与 REF165 见公共原理图。"])
    s.panel(780,570,375,152,f"SW{n} 读回刀与回路",["B 中接 "+("PE9" if n==1 else "PE11")+"，GPIO 内部上拉。","B 小接 GND；B 宽脚单独绝缘。","A、B 在同一拨钮上同时切换。"])
    s.write(f"channel-{n}.svg")

s=Sheet("公共电路   /   基准、电源与外部线束","两路共用一块 NUCLEO-H753ZI、一块 18366 和一个 U3。图内 3V3 是 CN8-7 的 3.3 V 输出。")
for k,(y,r1,r2,c,base,out) in enumerate([(196,"R31 15 kΩ","R32 10 kΩ","C31 100 nF","DIV132","REF132"),(397,"R33 10 kΩ","R34 10 kΩ","C32 100 nF","DIV165","REF165")]):
    s.text(33,y+4,"3V3");s.path([(79,y),(90,y)]);s.res(135,y,r1);s.path([(180,y),(245,y),(300,y)])
    s.dot(245,y);s.text(225,y-15,base,14)
    s.amp(300,y+22,"U3A" if k==0 else "U3B",("3","2","1") if k==0 else ("5","6","7"))
    s.path([(397,y+22),(454,y+22),(454,y+83),(280,y+83),(280,y+44),(300,y+44)])
    s.dot(454,y+22);s.path([(454,y+22),(491,y+22)]);s.text(495,y+27,out)
    s.path([(245,y),(245,y+62),(208,y+62)]);s.res(163,y+62,r2);s.path([(118,y+62),(72,y+62)])
    s.text(32,y+68,"GND");s.dot(245,y+62)
    s.path([(245,y+62),(245,y+111),(203,y+111)]);s.cap(163,y+111,c);s.path([(123,y+111),(72,y+111)]);s.text(32,y+116,"GND")
s.panel(615,105,540,166,"电源与地",["USB 5 V → CN1；JP2 断电选 STLK 1–2 或 CHGR 7–8。","3V3 → U1/U2/U3.8、LCD.1、分压上端与二极管.2。","GND → U1/U2/U3.4、BNC 壳、按钮回线、分压下端。","C0 10 µF 跨 3V3/GND；C33 100 nF 就近跨 U3 供电。","CN10-3 回模拟板底地，CN8-11 回 LCD 地。"])
s.panel(615,285,540,179,"LCD J1 · 按针号对线",["1 VCC → CN8-7；2 GND → CN8-11","3 DIN → PB5 / CN7-13；4 CLK → PA5 / CN7-10","5 CS → PD14 / CN7-16；6 DC → PD15 / CN7-18","7 RST → PF3 / CN7-20；8 BL → PG12 / CN10-2","SPI 单向发送；背光使用屏板上的驱动。"])
s.panel(615,478,540,172,"量程与按键",["SW1.B中 → PE9 / CN10-4；SW2.B中 → PE11 / CN10-6。","两只开关 B 小脚接 GND，B 宽脚悬空，固件开内部上拉。","K1 HOLD 一端 → PE14 / CN10-8，另一端 → GND。","K2 VIEW 一端 → PE13 / CN10-10，另一端 → GND。","红黑按钮用面板标字区分；按下均为低电平。"])
s.panel(34,567,542,110,"测量基准输出",["U3.1 → U1/2.3（1.32 V）；U3.7 → SW1/2.A小（1.65 V）。","C31/C32 接在分压点，输出端直接进反馈，勿跨接大电容。"])
s.text(36,733,"器件封装脚号摘自原厂引脚表。完整的引脚端点见 pins.csv；实际焊盘坐标和桥线号见顶面图与 jumpers.csv。",16)
s.write("common.svg")

