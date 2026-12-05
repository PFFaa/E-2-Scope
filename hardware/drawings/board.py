"""Generate editable SVG, pin-level netlist and solder list for the SP1-50x50-G board."""
from csv import writer
from collections import defaultdict
from html import escape
from math import hypot
from pathlib import Path

OUT = Path(__file__).resolve().parent
parts = {}
nets = defaultdict(list)
by_pad = {}

def component(ref, value, kind, pins):
    parts[ref] = (value, kind, {})
    for number, net, position in pins:
        assert net and number not in parts[ref][2]
        if isinstance(position, tuple):
            assert position not in by_pad, (ref, position, by_pad.get(position))
            by_pad[position] = f"{ref}.{number}"
        name = f"{ref}.{number}"
        parts[ref][2][number] = net, position
        nets[net].append((name, position))

def two(ref, value, kind, left, right):
    component(ref, value, kind, [(1,*left), (2,*right)])

def soic(ref, x, y, names):
    positions = [(x,y+i) for i in range(4)] + [(x+4,y+i) for i in (3,2,1,0)]
    component(ref, "OPA2320AIDR", "SOIC8",
              [(i+1,net,pos) for i,(net,pos) in enumerate(zip(names,positions))])

def channel(n, x, y):
    prefix = f"C{n}_"
    vin, neg, first, fb, second, adc, gain = [prefix+s for s in ("IN","SUM","FIRST","FB","OUT","ADC","GAIN")]
    def p(dx,dy):
        return (x+dx,y+dy)
    soic(f"U{n}",x,y,[first,neg,"REF132","GND",first,fb,second,"3V3"])
    def part(ref,value,kind,na,pa,nb,pb):
        two(ref,value,kind,(na,p(*pa)),(nb,p(*pb)))
    part(f"R{n}1","120 kΩ","0805",vin,(-4,1),neg,(-3,1))
    part(f"R{n}2","30.1 kΩ","0805",first,(-1,0),neg,(-1,1))
    part(f"C{n}1","2.2 pF C0G","0805",first,(-2,0),neg,(-2,1))
    component(f"D{n}","BAS70-04,215","SOT23",[(1,"GND",p(-4,4)),(2,"3V3",p(-2,4)),(3,neg,p(-3,2))])
    part(f"R{n}3","909 Ω","0805",second,(5,1),fb,(5,2))
    part(f"R{n}4","100 Ω","0805",fb,(6,2),gain,(7,2))
    part(f"R{n}5","33 Ω","0805",second,(6,1),adc,(7,1))
    part(f"C{n}3","100 nF","0805","3V3",(5,0),"GND",(6,0))
    two(f"C{n}2","47 pF C0G","ADC端0805",
        (adc,f"CH{n} ADC接头转板连续两焊盘之A"),("GND",f"CH{n} ADC接头转板连续两焊盘之B"))
    component(f"J{n}","BNC-50KY","面板",[("心",vin,"面板中心焊杯"),("壳","GND","机壳焊片")])
    component(f"SW{n}","MTS-202","面板",
              [("A中",gain,"模拟公共脚"),("A小","REF165","小档通脚"),("A宽",f"NC_SW{n}A","空脚"),
               ("B中",f"RANGE{n}","数字公共脚"),("B小","GND","小档通脚"),("B宽",f"NC_SW{n}B","空脚")])

channel(1,-14,-5)
channel(2,13,-5)
soic("U3",-1,5,["REF132","REF132","DIV132","GND","DIV165","REF165","REF165","3V3"])
two("R31","15 kΩ","0805",("3V3",(-5,6)),("DIV132",(-4,6)))
two("R32","10 kΩ","0805",("DIV132",(-4,7)),("GND",(-5,7)))
two("C31","100 nF","0805",("DIV132",(-4,8)),("GND",(-5,8)))
two("R33","10 kΩ","0805",("3V3",(5,8)),("DIV165",(6,8)))
two("R34","10 kΩ","0805",("DIV165",(6,9)),("GND",(5,9)))
two("C32","100 nF","0805",("DIV165",(6,10)),("GND",(5,10)))
two("C33","100 nF","0805",("3V3",(4,5)),("GND",(5,5)))
two("C0","10 µF 16 V","0805",("3V3",(0,-6)),("GND",(1,-6)))
component("V0","模拟供电","接线柱",[("线","3V3",(-1,-7))])
for x,ref in [(-20,"G1"),(0,"G0"),(20,"G2")]:
    component(ref,"背面地平面","双面焊地孔",[("孔","GND",(x,0))])
for ref,net in [("K1","HOLD"),("K2","VIEW")]:
    component(ref,"PBS-11B","面板",[("1",net,"按钮一端"),("2","GND","按钮另一端")])
lcdnets = ["3V3","GND","DIN","CLK","CS","DC","RST","BL"]
component("LCD","18366 / ILI9341","PH2.0",
          [(str(i+1),net,"LCD.J2 白色线座，与屏背 J1 同号孔断电对表") for i,net in enumerate(lcdnets)])
header = {"CN8-7":"3V3","CN8-11":"GND","CN10-3":"GND","CN7-12":"C1_ADC","CN9-7":"C2_ADC",
          "CN7-10":"CLK","CN7-13":"DIN","CN7-16":"CS","CN7-18":"DC","CN7-20":"RST",
          "CN10-2":"BL","CN10-4":"RANGE1","CN10-6":"RANGE2","CN10-8":"HOLD","CN10-10":"VIEW"}
component("MB1364","NUCLEO-H753ZI","主板",[(pin,net,pin) for pin,net in header.items()])
assert all(len(v)>1 or k.startswith("NC_") for k,v in nets.items())

def fmt(pos):
    return f"({pos[0]:+d},{pos[1]:+d})" if isinstance(pos,tuple) else pos

def export_csv(name,cols,rows):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as file:
        w=writer(file); w.writerow(cols); w.writerows(rows)

export_csv("pins.csv",["器件","型号或值","封装/位置","引脚","网络","顶面坐标或端子"],
           [[ref,value,kind,n,net,fmt(pos)] for ref,(value,kind,pins) in parts.items() for n,(net,pos) in pins.items()])

def shortest_tree(entries):
    """Each insulated jumper joins two actual pads; branch from closest pad."""
    if not entries: return []
    used,remaining=[entries[0]],entries[1:]
    result=[]
    while remaining:
        u,v=min(((u,v) for u in used for v in remaining),
                key=lambda pair:hypot(pair[0][1][0]-pair[1][1][0],pair[0][1][1]-pair[1][1][1]))
        result.append((u,v));used.append(v);remaining.remove(v)
    return result

links=[]
for net,entries in nets.items():
    internal=[entry for entry in entries if isinstance(entry[1],tuple)]
    groups=[internal]
    if net=="GND":
        groups=[[e for e in internal if (e[1][0] < -7 if group==0 else e[1][0] > 8 if group==1 else -7 <= e[1][0] <= 8)] for group in range(3)]
    for group in groups:
        links.extend((net,a,b) for a,b in shortest_tree(group))
export_csv("jumpers.csv",["线号","网络","端点A","顶面坐标A","端点B","顶面坐标B"],
           [[i,net,a,fmt(pa),b,fmt(pb)] for i,(net,(a,pa),(b,pb)) in enumerate(links,1)])

def svg_start(width,height):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Segoe UI,Microsoft YaHei,sans-serif"><rect width="100%" height="100%" fill="white"/>'

def txt(x,y,t,size=16,anchor="start",color="#173544"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(t))}</text>'

def line(x,y,X,Y,color="#326b73",width=2,dash=""):
    return f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'

def board(back=False,wire=False):
    w,h=1470,650
    def xy(p):
        return (735+(-1 if back else 1)*p[0]*30,285+p[1]*28)
    items=[svg_start(w,h),txt(34,32,"SP1-50X50-G  ／  "+("背面地平面 · 从顶面沿竖轴向右翻" if back else "顶面方焊盘 · 长边横向，标记朝上"),24)]
    items += [txt(34,58,"显示装配区域，每格 1.27 mm；坐标始终取自顶面。圆环 G1 / G0 / G2 是双面焊地孔。此图用于数格，不作开孔尺寸模板。",16)]
    if back:
        items.append('<rect x="48" y="74" width="1374" height="514" fill="#dfaf72" rx="12"/>')
    for i in range(-22,23):
        X,_=xy((i,0));items.append(txt(X,89,f"{i:+}",11,"middle"))
    for j in range(-7,11):
        _,Y=xy((0,j));items.append(txt(43,Y+4,f"{j:+}",12,"middle"))
        if not back:
            for i in range(-22,23):
                X,_=xy((i,0));items.append(f'<rect x="{X-11}" y="{Y-10}" width="22" height="20" rx="1" fill="#f0dfc8" stroke="#cfb592"/>')
    if wire:
        for n,(net,(a,pa),(b,pb)) in enumerate(links,1):
            X,Y=xy(pa);X2,Y2=xy(pb)
            col="#117976" if net=="GND" else "#cd4a3e" if net=="3V3" else "#4e64b3"
            items.append(f'<g><title>W{n} {net} {a} → {b}</title>'+line(X,Y,X2,Y2,col,2.8)+'</g>')
    for ref,(value,kind,pins) in parts.items():
        pts=[(num,xy(p),net) for num,(net,p) in pins.items() if isinstance(p,tuple)]
        if not pts or (back and kind!="双面焊地孔"):continue
        xs=[p[0] for _,p,_ in pts];ys=[p[1] for _,p,_ in pts]
        cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        if kind=="双面焊地孔":
            items.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="#f6dda8" stroke="#21665e" stroke-width="3"/>')
            items.append(txt(cx,cy+23,ref,13,"middle"))
            continue
        if wire:
            for num,(X,Y),net in pts:items.append(f'<circle cx="{X}" cy="{Y}" r="3" fill="#2c4649"><title>{ref}.{num} {net}</title></circle>')
            continue
        if kind=="SOIC8":
            items.append(f'<rect x="{min(xs)+10}" y="{min(ys)-9}" width="{max(xs)-min(xs)-20}" height="{max(ys)-min(ys)+18}" rx="5" fill="#283f4c"/>')
            items.append(txt(cx,cy+5,ref,21,"middle","#fff"))
            items.append(f'<circle cx="{min(xs)+21}" cy="{min(ys)+4}" r="4" fill="white"/>')
            for num,(X,Y),net in pts: items.append(txt(X,Y+4,num,12,"middle"))
        elif kind=="SOT23":
            points=" ".join(f"{x},{y}" for _,(x,y),_ in pts)
            items.append(f'<polygon points="{points}" fill="#c5a4d7" stroke="#715482"/>')
            items.append(txt(cx,cy+8,ref,13,"middle"))
            for num,(X,Y),net in pts:items.append(txt(X,Y+4,num,11,"middle"))
        elif len(pts)==2:
            items.append(line(*pts[0][1],*pts[1][1],"#b5cdd2",15))
            turn= f'transform="rotate(-90 {cx} {cy})"' if min(xs)==max(xs) else ""
            items.append(f'<g {turn}>'+txt(cx,cy+4,ref,12,"middle")+'</g>')
        else: items.append(txt(cx,cy+4,ref,14,"middle"))
    items.append(txt(35,615,"左/右信号区分别装 CH1 和 CH2。下方 U3 提供两路基准。电器端子和 ADC 旁的 47 pF 单列在引脚表中。",17))
    items.append(txt(35,640,"W 焊线表按两端坐标接线；三组地孔在背面整片铜面相连。器件号首位 1/2 对应通道。",15))
    return "".join(items)+"</svg>"

for name,back,wire in [("pads-top.svg",False,False),("pads-bottom.svg",True,False),("wires-top.svg",False,True)]:
    (OUT/name).write_text(board(back,wire),encoding="utf-8")

