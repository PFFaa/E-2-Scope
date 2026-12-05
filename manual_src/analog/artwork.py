"""Original 650 × 350 mm-independent vector diagrams for the bench manual."""
from html import escape
from math import ceil
import unicodedata

INK="#183d49"; BLUE="#225d90"; TEAL="#18736b"; RED="#af463c"; GOLD="#b16b17"
COL=[BLUE,TEAL,RED,GOLD,"#775389"]
def rect(x,y,w,h,fill,stroke="none",r=0,sw=1):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x,y,X,Y,c=INK,sw=2,dash=""):
    return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{X:.2f}" y2="{Y:.2f}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'
def circle(x,y,r,fill,stroke="none",sw=1):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,fill="none",stroke=INK,width=2):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'
def text(x,y,content,size=15,anchor="start",color=INK,bold=False):
    content=str(content)
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-weight="{700 if bold else 400}">{escape(content)}</text>'
def units(s):
    return sum(1 if unicodedata.east_asian_width(c) in 'WFA' else .58 for c in s)
def fit(x,y,s,width,size=15,anchor="start",color=INK,bold=False):
    return text(x,y,s,min(size,round(width/max(1,units(s)),1)),anchor,color,bold)
def wrap(s,n):
    lines=[];line_=''
    for ch in s:
        if ch=='\n' or (line_ and units(line_+ch)>n):
            lines.append(line_);line_=''
            if ch=='\n':continue
        line_+=ch
    if line_:lines.append(line_)
    return lines
def svg(title,items):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="650" height="350" viewBox="0 0 650 350" font-family="Microsoft YaHei, Noto Sans CJK SC, Arial, sans-serif"><title>'+escape(title)+'</title>'+rect(0,0,650,350,"#f6f9f7")+''.join(items)+'</svg>')
def device(kind):
    """Local icon frame 0..150 by 0..125. Each silhouette has physical pins/faces."""
    a=[];add=a.append
    if kind in ('board','ground','practice'):
        bottom=kind=="ground"
        add(path("M8 31 L122 20 L144 85 L31 102 Z","#b67b4e" if bottom else "#d5ba99","#846042"))
        if not bottom:
            for row in range(6):
                for col in range(11):
                    x=14+col*10+row*3.0;y=35+row*9-col*.9
                    add(rect(x,y,6.5,6.6,"#cb9c65","#9d713d",.3,.55))
        for x,y in [(16,36),(121,25),(32,96),(137,82)]:add(circle(x,y,2.1,"#fff"))
        if kind=="practice":
            for x,y in [(44,53),(64,57)]:
                add(rect(x,y,19,7,"#353e41"));add(rect(x,y,4,7,"#b1c4c5"));add(rect(x+15,y,4,7,"#b1c4c5"))
    elif kind in ('bench','scope','sdg','psu'):
        add(path("M9 28 L23 18 H132 L142 27 V97 H10 Z","#b9c6c6","#6c828a"))
        add(rect(9,28,131,73,"#dfe7e8","#596f77",3,2));add(rect(17,38,67,44,"#17313e"))
        if kind=='psu':
            add(text(21,56,"3.30 V",13,color="#a2edd0",bold=True));add(text(21,75,"0.03 A",12,color="#d3dca2"))
        else:
            for i in range(4): add(line(21,45+i*9,79,45+i*9,"#34545c",.6))
            add(path("M21 63 Q28 36 36 61 T51 61 T66 61 T79 62","none","#ade7c9",2))
        for x,y,r in [(99,49,7),(119,49,7),(106,72,10),(31,91,4),(56,91,4)]:
            add(circle(x,y,r,"#607980"));add(circle(x-1,y-1,r*.57,"#dce8e5"))
        label={"sdg":"OUTPUT","scope":"CH 1","bench":"CH 1","psu":"OUT"}[kind]
        add(text(88,95,label,8))
    elif kind=='calculator':
        add(rect(34,9,80,98,"#365562","#1c3d48",6,3));add(rect(43,20,62,23,"#daead8","#809586",3))
        add(text(73,36,"V",14,"middle"))
        for y in (52,69,86):
            for x in (45,63,81):add(rect(x,y,13,12,"#e4f0e9","#66857b",2))
    elif kind=='meter':
        add(rect(27,14,92,93,"#e7b956","#986225",9,3));add(rect(37,24,72,28,"#d7e6d4","#6d8076",2))
        add(text(73,43,"Ω / V",15,"middle"));add(circle(73,72,16,"#334f55"));add(line(66,78,81,64,"#e4ebd8",3))
        add(circle(52,98,4,"#303a40"));add(circle(93,98,4,RED))
        add(path("M52 100 Q35 118 13 99 L8 78"));add(path("M93 100 Q130 122 142 75","none",RED,2))
    elif kind=='smd':
        add(path("M26 61 L47 44 L99 44 L119 54 L98 73 H47 Z","#47504f","#293534"))
        add(path("M25 61 L25 74 L45 86 L46 72 Z","#becbcb","#87999d"));add(path("M98 73 L119 54 L119 68 L99 87 Z","#c4d2d3","#899b9d"))
        add(path("M46 72 L98 73 L99 87 L45 86 Z","#35433f","#253736"))
        add(path("M25 61 L46 44 L57 44 L37 66 Z","#bbc7c6","#8b9e9c"));add(path("M86 68 L108 49 L119 54 L99 73 Z","#c3cfcf","#879996"))
    elif kind in ('opa','diode','adapter'):
        if kind=='adapter':
            add(rect(11,22,126,80,"#37785c","#305544",4))
            for i in range(4):
                for y in [32,92]:add(circle(30+i*26,y,5,"#c6b28b"));add(circle(30+i*26,y,2.2,"#f9faf7"))
            for i in range(4):
                for y in [48,73]:add(rect(49+i*13,y,7,9,"#c5cac4"))
        elif kind=='opa':
            for i in range(4):
                y=37+i*13;add(rect(22,y,26,6,"#bec7c5","#82938f"));add(rect(102,y,26,6,"#bec7c5","#82938f"))
            add(rect(42,24,65,71,"#36484b","#18343e",5,2));add(circle(51,35,4,"#ddd5b3"));add(text(74,66,"2320",12,"middle","#ebf0eb"))
            add(text(21,37,"1",12,"end",BLUE,True));add(text(128,34,"8",12,color=BLUE,bold=True))
        else:
            for x in [44,93]:add(rect(x,73,12,24,"#b2c0be","#657676"))
            add(rect(69,21,12,25,"#b2c0be","#657676"));add(rect(38,41,74,36,"#394a47","#20352d",3))
            add(text(74,65,"74",14,"middle","#e1e7e5"));add(text(49,113,"1",13,"middle",BLUE));add(text(98,113,"2",13,"middle",BLUE));add(text(75,18,"3",13,"middle",BLUE))
    elif kind in ('iron','tweezers','wick','heatshrink'):
        if kind=='iron':
            add(path("M18 89 L50 62 L58 68 L24 91 Z","#b2bfbc","#586969"));add(path("M48 62 L103 24 L115 39 L60 74 Z","#4d6570",INK));add(line(115,33,140,23,"#30373b",4))
            add(rect(25,93,60,5,"#bd9f78"));add(rect(30,88,14,5,"#94b1b0"))
        elif kind=='tweezers':
            add(path("M26 92 L98 25 L106 32 L31 93 M38 96 L106 33 L115 38 L42 97","#b7c4c3",INK,1))
            add(rect(27,93,15,7,"#4a5853","#829590"));add(rect(27,93,3,7,"#c3ceca"));add(rect(39,93,3,7,"#c3ceca"))
        elif kind=='wick':
            add(circle(99,50,33,"#a7bbbd","#486569",3));add(circle(99,50,13,"#f1f5ed"));add(path("M75 65 Q60 90 26 89","none","#b97d41",7));add(rect(15,94,62,6,"#d3b899"))
        else:
            add(line(20,73,128,48,"#545d61",8));add(path("M53 57 L95 47 L101 65 L58 74 Z","#3a4c4e",INK));add(line(12,75,26,72,"#bf8847",3))
    elif kind in ('bnc','tee','coax'):
        def head(x,y):
            return rect(x,y,28,20,"#bac7c7","#668184",3)+rect(x+4,y-4,5,28,"#91a5a8","#526e71",2)
        if kind=='tee':
            add(head(18,60));add(head(103,60));add(rect(43,65,63,11,"#a2b3b2",INK));add(rect(70,33,12,34,"#a2b3b2",INK));add(head(64,21))
        elif kind=='bnc':
            add(path("M20 60 L58 43 L93 55 L53 75 Z","#aab9b9","#5d747b"));add(path("M22 61 L52 73 L51 92 L21 80 Z","#c3d0ce","#80999a"));add(head(45,50));add(line(83,59,127,59,"#ba9559",5));add(line(82,69,109,84,"#8b9699",4))
        else:
            add(path("M28 63 C48 105 88 102 119 60","none","#384546",6));add(head(8,43));add(head(110,42))
    elif kind in ('dpdt','button'):
        if kind=='dpdt':
            add(path("M40 53 L80 42 L107 55 L66 67 Z","#afbbb9","#546967"));add(path("M41 54 L66 67 L65 83 L40 69 Z","#48706d",INK));add(path("M66 67 L106 55 L106 71 L65 84 Z","#417373",INK))
            for x in (46,63,81):
                for dy in (0,11):add(line(x+dy,74+dy*.4,x+dy,89+dy*.4,"#9ba9a1",4))
            add(line(73,51,88,21,"#73838a",6));add(circle(89,20,4,"#b8c5c6"))
        else:
            add(rect(52,49,44,39,"#546260","#404c4b",7));add(rect(44,40,60,15,"#b6c0bc","#566b6c",6));add(rect(52,27,44,18,"#ae5047","#663934",7))
            for x in (60,90):add(line(x,85,x,102,"#a6b4a9",6))
    elif kind in ('mcu','lcd','usb','case','foot','drill','shield','cable','power','jumper','caseparts'):
        if kind=='mcu':
            add(rect(12,23,128,78,"#589a7b",INK,4));add(rect(15,39,21,19,"#b7c2c2",INK,2));add(rect(57,45,35,34,"#243d3e"));add(circle(61,49,2,"#dce0ba"))
            for x in (49,62,75,88,101,114,127):
                for y in (32,91):add(rect(x,y,6,5,"#262e2f"))
        elif kind=='lcd':
            add(rect(14,28,124,72,"#27698b",INK,5));add(rect(25,36,85,53,"#1f2e3d","#66828b",2));add(rect(115,42,15,37,"#eee9df","#bcc3bd",2))
            for y in range(45,78,4):add(line(116,y,127,y,"#948b81",1))
        elif kind=='usb':
            add(path("M52 63 Q72 97 121 68","none","#45575e",6));add(rect(20,43,34,26,"#71838a",INK,3));add(rect(10,48,13,16,"#b6c5c6",INK));add(rect(111,50,22,18,"#65767b",INK,3));add(rect(130,53,12,11,"#b9c4c4",INK,1))
        elif kind=='power':
            add(rect(36,36,76,53,"#e2e6e4","#78918f",8,2));add(rect(88,46,14,14,"#526363"));add(line(39,51,22,48,"#82908f",4));add(line(39,71,22,68,"#82908f",4));add(text(72,76,"5 V",17,"middle"))
        elif kind=='drill':
            add(path("M36 33 H92 L110 43 V60 L83 64 L64 96 H46 L58 59 H36 Z","#527e8b",INK));add(rect(97,43,26,14,"#485356"));add(line(123,50,145,50,"#899b9e",4))
        elif kind=='foot':
            for x,y in ((42,47),(90,45),(39,85),(95,83)):add(path(f"M{x-12} {y} q12 -12 24 0 v4 q-12 9 -24 0Z","#454c49",INK))
        elif kind=='caseparts':
            for x in (35,75,111):
                add(path(f"M{x-8} 39 l8 -5 8 5 v30 l-8 5 -8 -5Z","#c5bca4","#736e5e"))
                add(circle(x,40,3,"#77735f"));add(circle(x,94,11,"#c6c4af","#797c65"));add(circle(x,94,4,"#f6f9f7"))
        elif kind=='case':
            add(path("M14 45 L104 30 L139 51 L48 70 Z","#e6e7dc","#777f76"));add(path("M14 45 L48 70 V98 L14 73 Z","#c1c8bd","#777f76"));add(path("M48 70 L139 51 V79 L48 98 Z","#d8ded0","#777f76"));add(rect(73,72,20,7,"#7f908c"))
        elif kind=='shield':
            add(path("M13 72 L72 52","none","#354044",10));add(path("M65 54 L86 47","none","#b6b9a4",7));add(path("M78 53 L102 72","none","#aab4ad",4));add(path("M83 49 L112 40","none","#ecebe1",5));add(path("M109 42 L136 34","none","#ac8248",2))
        elif kind=='cable':
            for j,c in enumerate((RED,TEAL,BLUE)):
                add(path(f"M13 {41+j*15} Q65 {84+j*8} 123 {37+j*16}","none",c,3));add(rect(121,34+j*16,16,6,"#353c3a"));add(line(137,38+j*16,145,38+j*16,"#a3a7a5",2))
        else:
            add(rect(49,42,53,36,"#333f40",INK,4));add(rect(56,49,10,20,"#cfc6a5"));add(rect(82,49,10,20,"#cfc6a5"))
    else:raise ValueError(kind)
    return ''.join(a)
def plate(title,icons,foot):
    n=len(icons);a=[fit(20,35,title,608,22,bold=True),line(18,49,631,49,"#a7beb9",1)]
    gap=10; cell=(618-(n-1)*gap)/n
    for i,(kind,label,sub) in enumerate(icons):
        x=16+i*(cell+gap);color=COL[i%len(COL)]
        a.append(rect(x,68,cell,214,"white","#cfdbd8",9))
        scale=min((cell-12)/150,1.3);left=x+(cell-150*scale)/2
        a.append(f'<g transform="translate({left:.2f} 79) scale({scale:.3f})">'+device(kind)+'</g>')
        a.append(fit(x+cell/2,226,label,cell-10,18,"middle",color,True))
        words=wrap(sub,(cell-14)/13.5)
        for j,word in enumerate(words[:2]):a.append(fit(x+cell/2,247+j*17,word,cell-10,13.5,"middle"))
    a.append(rect(16,294,618,42,"#e7f2ed",r=8));a.append(fit(324,321,foot,595,15.5,"middle"))
    return svg(title,a)

