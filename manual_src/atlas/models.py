"""Per-family shapes and labelled landmarks for the 3D and print views."""
from geometry import *
def bench(s,kind):
    w,h,d=52,24,24
    if kind=="supply":w,h,d=33,27,24
    s.box(0,0,0,w,d,h,"cream");s.box(0,-d/2-.23,0,w-.4,.6,h-1,"grey")
    for x in [-w*.35,w*.35]:s.box(x,0,-h/2-1.1,4,d*.7,2,"black")
    s.box(-w*.15,-d/2-.65,2,w*.54,.8,h*.62,"black")
    s.box(-w*.15,-d/2-1.16,2,w*.48,.15,h*.5,"lcd")
    if kind in ("scope","generator"):
        freq=2 if kind=="scope" else 1
        pos=[(-w*.38+i*w*.46/24,-d/2-1.45,2+3.4*sin(i*freq*2*pi/24)) for i in range(25)]
        s.wire(pos,.27,"green",5)
        for i in range(3):
            for j in range(2):s.box(w*.19+i*w*.105,-d/2-1.15,2+j*3,2.6,1.8,1.5,"white")
        s.tube((w*.32,-d/2,8),(w*.32,-d/2-2.6,8),2.2,"metal")
        for i in range(4 if kind=="scope" else 2):
            x=(-.35+i*.23)*w if kind=="scope" else (.14+i*.25)*w
            s.tube((x,-d/2,-7),(x,-d/2-2.5,-7),1.65,"metal",10,.65)
        s.tag("输入 CH1" if kind=="scope" else "输出 CH1",(w*(-.35 if kind=="scope" else .14),-d/2-2.5,-7))
        s.tag("读屏 / 查实际面板",(-w*.14,-d/2-1.1,2))
    else:
        for x,col in [(-8,"black"),(5,"red")]:
            s.tube((x,-d/2,-8),(x,-d/2-3,-8),2.3,col,12,.75)
        for z in [3,9]:s.tube((10,-d/2,z),(10,-d/2-3,z),2.3,"black")
        s.tag("正 / 负输出",(5,-d/2-3,-8));s.tag("电压 / 限流设定",(10,-d/2-2,9))
def spool(s,kind):
    if kind=="tape":
        s.cyl(0,0,0,10.2,5,"cream",24,6.5);s.box(11.5,1,1,8,4,.4,"cream");s.tag("可书写纸带",(12,1,1.2));return
    s.cyl(0,0,-4,8,1,"blue",18,2.1);s.cyl(0,0,3,8,1,"blue",18,2.1)
    color="metal" if kind=="solder" else "copper"
    for i in range(5):s.cyl(0,0,-2.8+i*1.15,6.4,.95,color,18,2)
    if kind=="solder":s.wire([(5,1,2),(10,-2,2),(14,-7,1),(20,-5,0)],.38,color)
    else:s.prism([(4,1),(5,-1),(14,-6),(20,-4),(19,-2),(14,-4)],0,.4,color)
    s.tag("圆丝" if kind=="solder" else "扁平编织铜带",(16,-5,1))
def hex_sleeve(s, x, diameter, height):
    # Regular hex exterior and a separate round inside rim; the bore is schematic.
    outer_radius=diameter*1.12
    bore=diameter*.43
    base=-height/2
    def loops(z):
        outer=[];inner=[]
        for k in range(36):
            angle=k*2*pi/36
            radius=outer_radius*cos(pi/6)/cos((angle % (pi/3))-pi/6)
            outer.append((x+radius*cos(angle),radius*sin(angle),z))
            inner.append((x+bore*cos(angle),bore*sin(angle),z))
        return outer,inner
    low,hole_low=loops(base);high,hole_high=loops(base+height)
    for k in range(36):
        j=(k+1)%36
        s.face([low[k],low[j],high[j],high[k]],"metal")
        s.face([high[k],high[j],hole_high[j],hole_high[k]],"metal")
        s.face([low[j],low[k],hole_low[k],hole_low[j]],"metal")
        s.face([hole_low[j],hole_low[k],hole_high[k],hole_high[j]],"dark")

def fastener_comparison(s,kind):
    for x,diameter,label in [(-7.5,2.0,"M2"),(0,2.5,"M2.5"),(7.5,3.0,"M3")]:
        if kind=="screw":
            bottom,shoulder=-3.4,2.3
            s.cyl(x,0,bottom,diameter*.44,shoulder-bottom,"steel",20)
            for n in range(8):
                s.cyl(x,0,bottom+.15+n*.68,diameter*.5,.27,"metal",20)
            s.cyl(x,0,shoulder,diameter*.92,1.15,"metal",20)
            s.box(x,0,3.48,diameter*1.12,.27,.07,"dark")
            s.box(x,0,3.49,.27,diameter*1.12,.07,"dark")
            pt=(x,0,3.54)
        else:
            height=1.9 if kind=="nut" else 6.8
            hex_sleeve(s,x,diameter,height)
            pt=(x,0,height/2+.06)
        s.tag(label+" · 标称螺纹直径 "+format(diameter,"g")+" mm",pt)

def make(item):
    s=Scene();sh=item["shape"];b=s.box;c=s.cyl;w=s.wire;t=s.tag
    if sh=="nucleo":board(s)
    elif sh=="screen":screen(s)
    elif sh=="proto":proto(s)
    elif sh=="opa" or sh=="bas":ic(s,sh=="bas")
    elif sh in ("sop","sot"):adapter(s,sh=="sot")
    elif sh=="toggle":switch(s)
    elif sh.startswith("button_"):button(s,sh.split("_")[1])
    elif sh in ("res","cap"):
        b(0,0,1.35,16,9.7,2.7,"white" if sh=="res" else "tan");b(0,0,2.79,11.8,9.5,.35,"black" if sh=="res" else "tan")
        for x in [-6.9,6.9]:b(x,0,1.5,2.25,10,3.0,"metal")
        t("金属端帽",(-6.9,0,3));t("0805 本体；数值看包签",(0,0,3.1))
    elif sh=="bncjack":
        bnc_end(s,0,0,0,(0,0,1),"female");c(0,0,-2.4,5.9,2.6,"metal",6,3.0)
        c(0,0,-6,4,3.8,"steel");c(0,0,-9,.85,3.4,"gold")
        b(4.4,0,-4,1.4,2,6,"metal");t("中心信号",(0,0,10.6));t("外壳卡钉",(4,0,8.8));t("安装螺母",(4.5,1,-1))
    elif sh=="bnct":
        b(0,0,0,7,7,7,"metal")
        for v in [(-1,0,0),(1,0,0),(0,-1,0)]:bnc_end(s,*(mul(v,2)),v,"male" if v==(0,-1,0) else "female")
        t("公接头",(0,-12,0));t("母接口",(12,0,0))
    elif sh in ("rg58","sma"):plug(s,[(-23,6,1),(-14,-2,1),(-4,-7,1),(8,-7,1),(16,-3,1),(23,6,1)],sh)
    elif sh=="usb":
        w([(-19,1,0),(-15,-6,0),(-6,-10,0),(6,-9,0),(14,-3,0),(18,2,0)],1.2,"black")
        b(-19,5,0,8,9,4.5,"black");b(-19,12,0,7,6,3.4,"metal");b(-19,15.1,0,5.7,.15,2.4,"black");b(-19,15.25,-.45,4.8,.25,.65,"cream")
        b(18,5,0,6,7,3.2,"black");b(18,10,0,4.8,3.4,1.85,"metal");b(18,11.78,0,3.5,.2,.85,"black")
        t("USB-A 大头",(-19,13,1));t("Micro-B 小头",(18,10,1))
    elif sh=="ph8":
        b(-2,11,0,22,8,5,"cream");b(-2,14,2.7,15,2,.75,"cream");b(-2,15,0,19,.3,3.4,"dark")
        for i,col in enumerate(["black","red","cream","orange","blue","green","violet","grey"]):
            x=-10.5+i*2.4;w([(x,8,0),(x,2,0),(x*1.25,-7,0),(x*1.45,-13,0)],.65,col);b(x*1.45,-15,0,2.1,4.5,2.1,"black")
        t("八位定位外壳",(-2,11,3));t("逐芯贴标签",(12,-14,1))
    elif sh.startswith("dup") or sh.startswith("wire"):lead(s,sh)
    elif sh in ("male","female"):
        pins(s,0,0,8,2.54,False,sh)
        for i in range(8):b((i-3.5)*2.54,0,.15,.7,.7,6.1,"gold")
        t("外露针" if sh=="male" else "插孔",(-6.35,0,7));t("可焊脚",(8.89,0,-2.5))
    elif sh=="charger":
        b(0,0,0,22,31,15,"white")
        for x in [-4,4]:b(x,18.6,0,1.3,7.2,4,"metal")
        b(0,-15.8,0,12,.8,4,"black");b(0,-16.25,0,9,.3,1.2,"orange")
        t("USB 输出",(0,-16,0));t("封闭电源头 / 铭牌",(4,0,7.5))
    elif sh=="case":
        b(0,0,-8,36,22,1.2,"cream");b(0,10.5,-1,36,1.2,15,"cream");b(0,-10.5,-1,36,1.2,15,"cream")
        for x in [-17.4,17.4]:b(x,0,-1,1.2,22,15,"cream")
        for x in [-13.2,13.2]:
            for y in [-7,7]:c(x,y,-7.5,1.6,6,"tan",10,.55)
        b(0,20,9,36,22,1.3,"white");t("试装盒体",(0,-10.5,5));t("盖板",(0,19,9.7))
    elif sh=="washer":
        c(0,0,-.5,7,1,"cream",24,2.4)
        t("中心孔",(1.8,0,.5));t("平垫",(6.7,0,0))
    elif sh in ("screw","nut","standoff"):
        fastener_comparison(s,sh)
    elif sh=="foot":c(0,0,0,6.3,2.8,"black");c(0,0,-.4,6.3,.4,"cream");t("贴胶面",(0,0,-.45),"bottom")
    elif sh=="tie":
        b(0,0,0,2.6,30,.55,"white");b(0,14.5,0,5,4.5,2.7,"cream");b(0,14.5,1.4,2.4,.85,.1,"dark")
        for i in range(11):b(0,-12+i*1.05,.34,1.8,.3,.2,"tan")
        t("方锁头",(0,14.5,1.5));t("有齿带面",(0,-7,.45))
    elif sh=="heat":
        for i,col in enumerate(["black","red","blue"]):s.tube((i*4.2-4,-10,0),(i*4.2-4,7+i*1.8,0),1.35+i*.23,col,14,.95+i*.19)
        t("管内空心",(0,-10,0))
    elif sh in ("solder","braid","tape"):spool(s,sh)
    elif sh=="flux":c(0,0,0,8.8,5.4,"cream");c(0,0,5.4,9,1.4,"grey");b(0,0,6.86,8,6,.14,"white");t("按原容器标签分类",(0,0,6.9))
    elif sh in ("hook","probes"):
        for i,col in enumerate(["red","black"]):
            x=i*8-4
            s.tube((x,-6,0),(x,6,0),1.9,col)
            if sh=="hook":w([(x,6,0),(x,10,0),(x+1.5,11,0),(x+2,9,0)],.4,"metal");b(x,-7,0,4.4,2.1,3.3,col)
            else:s.tube((x,6,0),(x,11.5,0),.45,"metal")
            w([(x,-6,0),(x,-11,0),(x-2,-14,0)],.62,col)
        if sh=="probes":
            s.tube((11,-8,0),(11,6,0),2.25,"grey");s.tube((11,6,0),(11,10,0),.65,"metal");w([(11,3,0),(15,3,0),(16,-2,0)],.4,"black");b(16,-3,0,1.2,3.2,1.4,"metal")
        t("钩头" if sh=="hook" else "金属笔尖",(-4,10,0));t("绝缘手柄",(4,0,1))
    elif sh=="tweezer":
        for side in [-1,1]:w([(0,-13,0),(side*2,-6,0),(side*2.5,4,0)],.8,"steel");w([(side*2.5,4,0),(side*2,10,0),(side*.8,15,0)],.72,"cream")
        t("陶瓷尖端",(0,14,0))
    elif sh in ("scope","generator","supply"):bench(s,sh)
    elif sh=="meter":
        b(0,0,0,17,30,5,"orange");b(0,8,2.65,13,7,.6,"lcd");c(0,-2,2.7,4.5,1.6,"black");b(0,-2,4.4,1.2,5,.45,"grey")
        for i,col in enumerate(["red","black","red"]):c(i*4.5-4.5,-11,2.6,1.65,.5,col,12,.9)
        t("档位旋钮",(0,-2,4.5));t("笔插孔",(0,-11,3))
    elif sh=="iron":
        b(-6,0,0,15,13,8,"blue");b(-6,-6.6,0,10,.4,3.6,"lcd")
        w([(-6,6,0),(-4,12,0),(7,12,0),(9,6,0)],.7,"black")
        s.tube((9,6,0),(10,-3,0),1.8,"black");s.tube((10,-3,0),(11,-10,0),.75,"metal");s.tube((11,-10,0),(11.4,-13,0),.32,"steel");t("烙铁头",(11.4,-13,0));t("控温底座",(-6,0,4))
    elif sh=="air":
        s.tube((0,-7,1),(0,7,1),3.5,"blue");s.tube((0,7,1),(0,14,1),2.1,"metal",14,1.3);b(0,-2,-4.6,4.7,5,11,"black");t("送风喷口",(0,14,1));t("隔热手柄",(0,-2,-9))
    elif sh=="drill":
        s.tube((0,-8,4),(0,5,4),3.5,"blue");s.tube((0,5,4),(0,9,4),2.5,"black");s.tube((0,9,4),(0,15,4),.65,"steel")
        b(0,-5,-2,4,5,10,"blue");b(0,-5,-7.5,7,8,2.6,"black");t("钻头",(0,15,4));t("夹头",(0,8,4))
    elif sh=="caliper":
        b(0,0,0,32,2,.9,"metal");b(-13,-4.5,0,1.7,10,.9,"steel");b(-2,-4.5,0,1.7,10,.9,"steel");b(-2,0,.6,6,4,1.5,"metal");b(-2,0,1.4,4,2.4,.15,"lcd")
        for i in range(12):b(i*1.3,-.6,.51,.12,.6,.1,"dark")
        t("外测量爪",(-8,-8,0));t("滑尺读数",(-2,0,1.5))
    elif sh=="cutter":
        for side in [-1,1]:
            w([(side*4,-12,0),(side*2.5,-4,0),(0,0,0)],1.6,"red");w([(0,0,0),(side*3,5,0),(side*.65,9,0)],.95,"steel")
        c(0,0,0,1.6,1.5,"metal");t("刃口",(0,8,1));t("握柄",(3,-9,0))
    else:raise ValueError(sh)
    if not s.tags:s.tag(item["title"],(0,0,0))
    return s

