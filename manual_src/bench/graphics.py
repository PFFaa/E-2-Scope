"""Printable original diagrams. Coordinates in each diagram use a 650 by 350 view."""
import math
from html import escape
def svg(s): return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 350" width="650" height="350" font-family="Microsoft YaHei, sans-serif">'+s+'</svg>'
navy="#173c50"; blue="#076b85"; green="#117451"; orange="#a34b27"; muted="#486774"
def rect(x,y,w,h,fill,stroke="none",r=6):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def line(x,y,X,Y,c=navy,width=3,dash=""):return f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash}"/>'
def txt(x,y,s,size=19,c=navy,anchor="start",bold=False):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>'
def jack(x,y):return f'<circle cx="{x}" cy="{y}" r="10" fill="#fff" stroke="{navy}" stroke-width="3"/><circle cx="{x}" cy="{y}" r="3" fill="{navy}"/>'
def unit(x,y,w,name,port): return rect(x,y,w,70,"#e6f3f2",blue)+txt(x+10,y+27,name,18,navy,bold=True)+txt(x+10,y+55,port,16,muted)
def wire(kind):
    if kind=="short":
        face='<circle cx="215" cy="150" r="63" fill="#b9cbca" stroke="#274854" stroke-width="4"/><circle cx="215" cy="150" r="47" fill="#f9faf0" stroke="#637e80" stroke-width="3"/><circle cx="215" cy="150" r="11" fill="#b99554" stroke="#58472a" stroke-width="3"/>'
        bridge='<path d="M215 150 H365 V244 H178 V201" fill="none" stroke="#a34b27" stroke-width="7" stroke-linejoin="round"/><circle cx="178" cy="201" r="5" fill="#a34b27"/>'
        return face+bridge+txt(50,48,"作品 CH1 · 从正面看插口",22,navy,bold=True)+txt(390,153,"一端插中心",20,orange)+txt(390,197,"另一端夹外圈",20,orange)+txt(50,307,"先拆下发生器，再用短线连接这两个金属点。",20,blue)
    if kind=="rin":
        return unit(12,85,116,"发生器","CH1")+line(127,125,230,125)+rect(230,108,110,32,"#fce6c8",orange)+txt(285,131,"Rs",18,orange,"middle",True)+line(340,125,485,125)+unit(486,85,145,"作品 CH1","宽档／小档")+line(177,125,177,200,green)+line(412,125,412,200,blue)+txt(177,225,"探头 1 · Vs",19,green,"middle")+txt(412,225,"探头 2 · Vx",19,blue,"middle")+line(65,265,563,265,muted,3,"7 5")+txt(324,301,"两只探头的地夹都接公共外圈",20,navy,"middle")
    if kind=="dual":
        s=""
        for y,n,c in [(55,1,blue),(195,2,orange)]:
            s+=unit(10,y,123,"发生器","CH"+str(n))+line(133,y+35,248,y+35,c,5)+rect(247,y+24,34,22,"white",c)+txt(264,y+42,"T",15,c,"middle",True)+line(281,y+35,415,y+35,c,5)+unit(416,y,195,"作品输入","CH"+str(n))+line(262,y+47,262,y+79,c,4)+line(262,y+79,423,y+79,c,4)+txt(427,y+84,"参考仪 C"+str(n),16,c)
        return s
    if kind=="sum":
        return unit(20,36,142,"发生器 CH1","1 kHz 正弦")+unit(20,181,142,"发生器 CH2","3 kHz 正弦")+line(162,70,270,135)+line(162,214,270,150)+rect(270,102,124,81,"#fff1dd",orange)+txt(333,149,"内部相加",21,orange,"middle",True)+line(394,142,490,142,blue,5)+unit(490,105,143,"唯一接线口","源 CH1 OUT")+txt(323,286,"两路加法在发生器里面完成。",21,navy,"middle")
    if kind=="tee":
        return unit(12,85,138,"发生器","CH1 输出")+line(150,120,286,120,blue,5)+rect(285,105,38,31,"white",blue)+txt(304,128,"T",20,blue,"middle",True)+line(323,120,407,120,blue,5)+unit(407,85,191,"作品 CH1","面板输入口")+line(303,136,303,236,green,5)+line(303,236,407,236,green,5)+unit(407,203,191,"台式参考仪","C1 · DC1M")+txt(18,311,"T 贴在作品输入口。两台表在这里看同一点。",19)
    return unit(30,100,180,"发生器 SDG1062X","CH1 输出")+line(210,135,450,135,blue,7)+unit(450,100,174,"参考仪 SDS5054X","C1 输入")+jack(210,135)+jack(450,135)+txt(329,115,"BNC 公对公",18,blue,"middle")+txt(326,243,"插头的槽对准凸点 → 推入 → 转动外圈",22,navy,"middle")
def plot(d):
    _,shape,label,amp,unitname,phase,duty=d
    x0,x1=65,596; y0,y1=34,259
    s=rect(x0,y0,x1-x0,y1-y0,"#f3f8f8","#abc7c7")
    for ix in range(1,11):s+=line(x0+ix*(x1-x0)/11,y0,x0+ix*(x1-x0)/11,y1,"#c7dada",1)
    griddiv=5 if unitname=="mV" and amp==50 else 4
    for iy in range(1,griddiv+3):s+=line(x0,y0+iy*(y1-y0)/(griddiv+3),x1,y0+iy*(y1-y0)/(griddiv+3),"#c7dada",1)
    center=(y0+y1)/2; height=(y1-y0)*griddiv/(griddiv+3)/2
    for offset,col in ([(0,blue),(phase/360,orange)] if shape=="phase" else [(0,blue)]):
        pts=[]
        for i in range(561):
            cyc=i/560*2.85+offset
            if shape=="sq":y=1 if cyc%1<duty else -1
            elif shape in ("tri","down"):y=2/math.pi*math.asin(math.sin(2*math.pi*cyc))
            else:y=math.sin(2*math.pi*cyc)
            pts.append(f"{x0+(x1-x0)*i/560:.1f},{center-y*height:.1f}")
        s+='<polyline points="'+' '.join(pts)+f'" fill="none" stroke="{col}" stroke-width="3.8"/>'
    off=1 if shape=="up" else -.5 if shape=="down" else 0
    s+=txt(58,center-height+6,f"{off+amp/2:g}",16,muted,"end")+txt(58,center+height+6,f"{off-amp/2:g}",16,muted,"end")+txt(53,24,unitname,16,muted,"end")
    return s+txt(325,301,label,21,navy,"middle",True)+txt(325,331,"示意波形 · 实际数值写在本页记录栏",15,muted,"middle")
def make(d):
    typ,*v=d
    if typ=="wire":return svg(wire(v[0]))
    if typ=="wave":return svg(plot(d))
    if typ=="peaks":
        s=line(80,245,568,245)+line(80,245,80,45)+txt(85,32,"电压高度",17)+txt(568,274,"频率",17,navy,"end")
        for x,h,l in [(204,166,v[0]),(426,83 if "2" in v[2] else 55,v[1])]:
            s+=line(x,243,x,243-h,blue,11)+txt(x,273,l,19,navy,"middle")
        return svg(s+txt(324,314,"小峰 / 大峰 "+v[2]+"（理想示例）",20,blue,"middle",True))
    if typ=="prompt":
        return svg(rect(16,22,618,298,"#e9f4ef",green)+''.join(txt(44,85+54*i,t,21,navy,bold=(i==0)) for i,t in enumerate(v)))
    if typ=="formula":
        return svg(txt(40,58,v[0],24,blue,bold=True)+''.join(rect(40,81+71*i,565,59,"#e8f2f1" if i<2 else "#d3eade")+txt(57,119+71*i,t,22,navy,bold=(i==2)) for i,t in enumerate(v[1:])))
    return svg(''.join(rect(42,37+i*94,566,72,["#e8f2f4","#e7efe6","#f7ecd9"][i])+txt(74,83+i*94,t,24,navy,bold=True) for i,t in enumerate(v[0])))
