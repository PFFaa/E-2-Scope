from pathlib import Path
import csv, json, re, collections
from artwork import *

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parents[1]/'hardware/drawings'
def records(name): return list(csv.reader((DATA/name).open(encoding='utf-8-sig',newline='')))[1:]
pins=records('pins.csv')
wires={int(r[0]):r for r in records('jumpers.csv')}
parts=collections.defaultdict(list)
for row in pins:parts[row[0]].append(row)
pages=[]; covered_pins=set(); covered_wires=[]
def xy(s): return tuple(map(int,re.findall(r'[+-]?\d+',s)))
def slot(title,lead,steps,ok,fix,art,role='AB',gate=False):
    assert 1<=len(steps)<=5
    i=len(pages)+1
    file=f'a{i:02}.svg'
    (ROOT/file).write_text(art,encoding='utf8')
    pages.append(dict(title=title,lead=lead,steps=steps,ok=ok,fix=fix,art=file,role=role,gate=gate))
    assert gate==(i%6==0),(i,title)
def card(title,lead,steps,ok,fix,icons,foot,role="AB",gate=False):
    slot(title,lead,steps,ok,fix,plate(title,icons,foot),role,gate)
def gate(title,lead,steps,ok,fix,icons,foot,role="AB"):card(title,lead,steps,ok,fix,icons,foot,role,True)
def refkey(row): return row[0]+'.'+row[3]
def mark(*refs):
    for ref in refs:
        assert ref in parts
        covered_pins.update(refkey(row) for row in parts[ref])
def grid(title,groups,pieces=False):
    pts=[p for label,coords in groups for p in coords]
    x0=min(x for x,y in pts)-1;x1=max(x for x,y in pts)+1
    y0=min(y for x,y in pts)-1;y1=max(y for x,y in pts)+1
    step=min(38,351/(x1-x0+1),181/(y1-y0+1))
    sx=52+(350-(x1-x0)*step)/2;sy=87+(178-(y1-y0)*step)/2
    def pos(p):return (sx+(p[0]-x0)*step,sy+(p[1]-y0)*step)
    a=[fit(17,31,title,610,22,bold=True),text(18,56,"顶面放大图 · 横向数 X，向下数 Y",14),line(18,64,630,64,"#a5b9b3",1)]
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            X,Y=pos((x,y));size=step*.70;a.append(rect(X-size/2,Y-size/2,size,size,'#e7d2ad','#ceb68b',1,.6))
    for x in range(x0,x1+1):
        if step>=19 or x in (x0,x1) or (x%5==0 and x0+1<x<x1-1):
            X,Y=pos((x,y0));a.append(text(X,Y-step*.52,f"{x:+}",min(12,step),"middle"))
    for y in range(y0,y1+1):
        if step>=16 or y in (y0,y1) or (y%3==0 and y0+1<y<y1-1):
            X,Y=pos((x0,y));a.append(text(X-step*.60,Y+3,f"{y:+}",min(12,step),"end"))
    for i,(name,coords) in enumerate(groups):
        c=COL[i%len(COL)]
        point=[pos(p) for p in coords]
        if pieces and len(coords)==8:
            xs,ys=zip(*point);a.append(rect(min(xs)+step*.24,min(ys)-step*.25,max(xs)-min(xs)-step*.48,max(ys)-min(ys)+step*.50,"#3b4747",r=3))
            a.append(circle(min(xs)+step*.43,min(ys)+step*.03,2.9,'white'))
            for k,(X,Y) in enumerate(point,1):a.append(text(X,Y+4,k,13,"middle",INK,True))
        elif len(coords)==3 and pieces:
            a.append(path("M"+" L".join(f"{X} {Y}" for X,Y in point)+" Z","#d5c9df","#7a6586",1))
            for k,(X,Y) in enumerate(point,1):a.append(text(X,Y+4,k,13,"middle",INK,True))
        else:
            if len(point)>1:a.append(line(*point[0],*point[-1],c, max(2,step*.21) if pieces else 2.8))
            for j,(X,Y) in enumerate(point):a.append(circle(X,Y,min(5.7,step*.25),c if pieces and j==0 else "white",c,2))
        x=418;y=94+i*39;a.append(circle(x,y-4,5,c));a.append(fit(x+12,y,name,192,15.5,bold=True))
        if len(coords)<=3:a.append(fit(x+12,y+15,' ↔ '.join(f'({x:+},{y:+})' for x,y in coords),196,12.3))
        elif len(coords)==8:a.append(fit(x+12,y+18,"圆点端左上为 1 脚",190,13))
    a.append(rect(15,289,620,48,"#e3efe9",r=6))
    hint="两端小件：实心为 1 端，空心为 2 端。芯片按数字认脚。铜格本来各自绝缘。" if pieces else "金色格各自绝缘。圆点是接线端；线跨过别的格子时只焊两端。"
    a.append(fit(325,318,hint,598,16,"middle"))
    return svg(title,a)
def install(title,refs,lead,extra,ok,fix,role="AB"):
    obj=[parts[k] for k in refs];mark(*refs)
    groups=[(a[0][0]+'  '+a[0][1],[xy(r[5]) for r in a]) for a in obj]
    steps=[]
    for a in obj:
        n,val,kind=a[0][:3]
        if len(a)==8:
            steps.append(f"靠芯片圆点的一排从上往下数。"+'、'.join(f"{r[3]}脚{r[5]}" for r in a[:4])+"。")
            steps.append("另一排从下往上数。"+'、'.join(f"{r[3]}脚{r[5]}" for r in a[4:])+"。")
        elif len(a)==3:
            steps.append(f"拿 {n}（{val}），单脚朝上。"+'、'.join(f"{r[3]}脚焊{r[5]}" for r in a)+"。")
        else:steps.append(f"放 {n}（{val}）：把 {a[0][5]} 的一端记为 {n}.1，另一端焊 {a[1][5]}，记为 {n}.2。")
    if extra: steps.append(extra)
    slot(title,lead,steps,ok,fix,grid(title,groups,True),role)
def bridges(title,ids,lead,ok,fix):
    rows=[wires[i] for i in ids]
    steps=[f"W{n}：从 {a} {pa} 接到 {b} {pb}。" for n,net,a,pa,b,pb in rows]
    groups=[(f"W{n}   {a} → {b}",[xy(pa),xy(pb)]) for n,net,a,pa,b,pb in rows]
    covered_wires.extend(ids);slot(title,lead,steps,ok,fix,grid(title,groups))
def connect(title,lead,connections,ok,fix,role='AB'):
    # Each printed row is an explicit endpoint-to-endpoint wire, with a distinct color and marker.
    a=[fit(18,32,title,610,22,bold=True),text(18,57,"对着两端标签装线；拔插前关掉电源和信号输出。",14),line(15,67,634,67,"#aac1b7",1)]
    for i,(left,right,inner) in enumerate(connections):
        y=94+i*44;a.extend([rect(16,y-15,206,33,'white','#bfcfc6',6),rect(438,y-15,196,33,'white','#bfcfc6',6),fit(119,y+7,left,197,15,"middle"),fit(536,y+7,right,186,15,"middle"),line(223,y+1,435,y+1,COL[i],2.8),circle(225,y+1,4,COL[i]),circle(434,y+1,4,COL[i])])
        if inner:a.append(fit(329,y-4,inner,200,12,"middle",COL[i]))
    a.append(rect(15,296,620,40,"#e4f0e9",r=6));a.append(fit(323,322,"对上板上小字和脚号。每接好一条，再查下一条。",591,16,"middle"))
    steps=[f"{l} 接到 {r}"+(f"（{m}）。" if m else "。") for l,r,m in connections]
    slot(title,lead,steps,ok,fix,svg(title,a),role)

def measure(title,lead,rows,ok,fix):
    a=[fit(17,32,title,610,22,bold=True),text(19,61,"前端已由 3.30 V 限流源供电；黑表笔固定 G0。",15)]
    steps=[]
    for i,(point,target,label) in enumerate(rows):
        Y=96+49*i
        a.extend([rect(20,Y-17,260,34,"white","#c9d6d3",5),fit(150,Y+5,point,245,15,"middle",RED,True),
                  line(282,Y,339,Y,RED,2),circle(282,Y,4,RED),rect(340,Y-17,170,34,"#e7f1e8",r=5),
                  text(425,Y+5,target,17,"middle",TEAL,True),fit(575,Y+5,label,117,13,"middle")])
        steps.append(f"{point.replace('红笔 ','红表笔轻碰 ')}，读表并记录；设计预期{target}（{label}）。")
    a.append(text(325,321,"直流 V 档读数。表上写多少就记多少。",16,"middle",INK,True))
    slot(title,lead,steps,ok,fix,svg(title,a))

