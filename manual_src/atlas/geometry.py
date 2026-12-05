"""Small parametric solid models, millimetre-like illustration coordinates, Z up."""
from math import cos, sin, pi, sqrt
from collections import defaultdict
P={
 "pcb":"#187759","white":"#e2e7df","silk":"#f5f2dd","black":"#293334",
 "dark":"#415154","metal":"#b4c3bd","steel":"#768686","gold":"#c89f54",
 "copper":"#ae734d","tan":"#bf976a","red":"#bf5541","blue":"#426d96",
 "lcd":"#27424d","green":"#56a987","orange":"#d48341","cream":"#e4d9af",
 "grey":"#8a9993","soft":"#566263","violet":"#776b94"
}
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(v,k):return tuple(x*k for x in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(v):return mul(v,1/max(1e-9,sqrt(dot(v,v))))
class Scene:
    def __init__(self):self.faces=[];self.tags=[]
    def face(self,pts,c):self.faces.append((pts,P.get(c,c)))
    def tag(self,name,p,side="any"):self.tags.append(dict(text=name,point=p,side=side))
    def prism(self,xy,z0,z1,c):
        bottom=[(x,y,z0) for x,y in xy];top=[(x,y,z1) for x,y in xy]
        self.face(bottom[::-1],c);self.face(top,c)
        for i in range(len(top)):self.face([bottom[i-1],bottom[i],top[i],top[i-1]],c)
    def box(self,x,y,z,w,h,d,c):
        self.prism([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],z-d/2,z+d/2,c)
    def tube(self,a,b,r,c,n=12,ri=0):
        axis=unit(sub(b,a));u=unit(cross(axis,(0,0,1) if abs(axis[2])<.9 else (0,1,0)));v=cross(axis,u)
        def loop(p,radius):return [plus(p,plus(mul(u,radius*cos(i*2*pi/n)),mul(v,radius*sin(i*2*pi/n)))) for i in range(n)]
        a1=loop(a,r);b1=loop(b,r);ia=loop(a,ri) if ri else [];ib=loop(b,ri) if ri else []
        for i in range(n):
            j=(i+1)%n;self.face([a1[i],a1[j],b1[j],b1[i]],c)
            if ri:
                self.face([a1[j],a1[i],ia[i],ia[j]],c);self.face([b1[i],b1[j],ib[j],ib[i]],c);self.face([ia[j],ia[i],ib[i],ib[j]],c)
        if not ri:self.face(a1[::-1],c);self.face(b1,c)
    def cyl(self,x,y,z,r,h,c,n=16,ri=0):self.tube((x,y,z),(x,y,z+h),r,c,n,ri)
    def wire(self,coords,r,c,n=8):
        for a,b in zip(coords,coords[1:]):self.tube(a,b,r,c,n)
    def ellipse(self,x,y,z,rx,ry,rz,c):
        rings=[]
        for j in range(7):
            phi=-pi/2+(j+.001)*pi/6 if j==0 else (-pi/2+(j-.001)*pi/6 if j==6 else -pi/2+j*pi/6)
            rings.append([(x+rx*cos(phi)*cos(i*pi/8),y+ry*cos(phi)*sin(i*pi/8),z+rz*sin(phi)) for i in range(16)])
        for j in range(6):
            for i in range(16):self.face([rings[j][i],rings[j][(i+1)%16],rings[j+1][(i+1)%16],rings[j+1][i]],c)
def pins(s,x,y,n,step,along_y,style="male",count2=1):
    for j in range(count2):
        for i in range(n):
            px=x+(j*step if along_y else (i-(n-1)/2)*step);py=y+((i-(n-1)/2)*step if along_y else j*step)
            if style=="female":s.box(px,py,4,step*.95,step*.95,5,"black");s.box(px,py,6.53,step*.52,step*.52,.1,"dark")
            else:s.box(px,py,2,step*.95,step*.95,2.2,"black");s.box(px,py,4.6,step*.36,step*.36,4.7,"gold")
def micro(s,x,y,z):
    s.box(x,y,z,8,5,3,"metal");s.box(x,y+2.52,z,6.8,.08,1.7,"black")
    s.box(x,y+2.59,z,4.8,.15,.5,"grey")
def board(s):
    s.box(0,0,0,68,136,1.5,"white")
    micro(s,14,65,2.4);micro(s,-14,-65,2.3)
    s.box(-5.5,53,1.8,10,10,1.6,"black")
    s.box(0,3,2.0,21,21,2.2,"black")
    for i in range(14):
        off=(i-6.5)*1.4
        for side in [-1,1]:
            s.box(side*11.3,3+off,1.2,2,.5,.6,"metal");s.box(off,3+side*11.3,1.2,.5,2,.6,"metal")
    pins(s,23.8,53,4,2.6,True,"male",2);s.box(25.1,56.9,5.8,5.8,2.6,2.8,"black")
    for x in [-23.5,23.5]:
        pins(s,x,16,12,2.54,True,"female")
        pins(s,x,-23,12,2.54,True,"female")
    for x in [-32,30.5]:
        s.box(x+.7,-7,1.1,3.8,91,.5,"tan")
        for i in range(28):
            s.box(x,-47+i*3.2,1.46,1.15,1.15,.22,"gold");s.box(x+1.8,-47+i*3.2,1.46,1.15,1.15,.22,"gold")
    s.box(10,-61,7,16,15,13,"metal");s.box(10,-68.6,7,12,.4,9,"black")
    for x,col in [(-27,"blue"),(27,"black")]:
        s.box(x,-60,2,6,7,2,"steel");s.cyl(x,-60,3,2.8,2.5,col)
    for x,y in [(-29,45),(20,39),(-18,-52),(20,-48)]:s.cyl(x,y,.81,2.2,.12,"tan");s.cyl(x,y,.94,1.4,.1,"dark")
    s.tag("CN1 · ST-LINK Micro-B",(14,65,4))
    s.tag("JP2 · 供电选择",(25,53,7))
    s.tag("U14 · 主芯片",(0,3,4))
    s.tag("CN13 · 用户 USB",(-14,-65,4))
    s.tag("CN7 / CN10 一侧",(23,-6,6));s.tag("CN8 / CN9 一侧",(-23,-6,6))
def screen(s):
    s.box(0,0,0,70.5,43.3,1.5,"blue")
    s.box(-1,0,1.4,58,39,1.6,"black");s.box(-1,0,2.4,48.96,36.72,.45,"lcd")
    for x in [-31,31]:
        for y in [-18,18]:s.cyl(x,y,.77,1.6,.15,"metal");s.cyl(x,y,.94,1.05,.1,"dark")
    # Coordinates seen from rear with upright text: J2 on left, J1 on right.
    s.box(28,0,-3.0,7.0,20,4.7,"cream");s.box(28,0,-5.48,4,16,.4,"dark")
    for i in range(8):
        y=(3.5-i)*2
        s.box(28,y,-5.7,2,.6,.45,"gold");s.box(-28,(3.5-i)*2.54,-.9,3,1.8,.4,"gold")
    s.tag("J2 · PH2.0 八芯插座",(28,0,-5.7),"bottom");s.tag("VCC · 顶端",(28,7,-5.7),"bottom");s.tag("BL · 末端",(28,-7,-5.7),"bottom")
    s.tag("J1 · 并联焊盘",(-28,0,-1),"bottom");s.tag("显示面",(-1,0,2.7),"top")
    for i,name in enumerate(("VCC","GND","DIN","CLK","CS","DC","RST","BL")):
        s.tag("J2 信号 · "+name,(28,(3.5-i)*2,-5.7),"bottom")
def proto(s):
    s.box(0,0,0,80,50,1.6,"pcb");s.box(0,0,-.86,78.8,48.8,.15,"copper")
    for x in range(-36,37,3):
        for y in range(-20,21,3):s.box(x,y,.89,2.42,2.42,.18,"gold")
    for x in [-35,35]:
        for y in [-20,20]:
            for z in [.99,-.97]:s.cyl(x,y,z,2.1,.16,"dark",10)
    for x in [-25,-12.5,0,12.5,25]:
        for y in [-12.5,0,12.5]:
            for z in [1.0,-1.1]:s.cyl(x,y,z,.6,.12,"black",8)
    s.tag("顶面独立盘 · 格子放大示意",(-14,9,1.1),"top");s.tag("背面连续地铜",(0,3,-1.2),"bottom");s.tag("穿孔 · 需两面焊",(12.5,0,1.2))
def ic(s,three=False):
    w,h=(8,8) if three else (11,15)
    s.box(0,0,2,w,h,3.6,"black")
    if three:
        for x,y,n in [(-3,-6,1),(3,-6,2),(0,6,3)]:
            q=1 if y>0 else -1;s.box(x,q*4.6,1.2,1.6,2.2,1.5,"steel");s.box(x,y,.4,2,2.1,.8,"metal");s.tag(str(n)+" 脚",(x,y,.8))
    else:
        for side in [-1,1]:
            for i in range(4):
                y=(1.5-i)*3.25
                s.box(side*6.2,y,1.35,2.1,1.25,1.55,"steel")
                s.box(side*7.35,y,.4,2,1.4,.8,"metal")
        s.cyl(-3.6,5.1,3.85,.8,.18,"grey");s.tag("定位点 · 1脚 OUT A",(-7.5,4.875,.8))
        s.tag("4脚 V−",(-7.5,-4.875,.8));s.tag("8脚 V+",(7.5,4.875,.8))
def adapter(s,three):
    s.box(0,0,0,20,18 if not three else 13,1,"pcb")
    for side in [-1,1]:
        for i in range(4 if not three else 3):
            y=4.5-i*3.0; s.cyl(side*8,y,.52,1.14,.2,"gold",10,.55)
    coords=[(-2,-2),(2,-2),(0,2)] if three else [(side*3.1,4.5-i*3) for side in [-1,1] for i in range(4)]
    for x,y in coords:s.box(x,y,.58,1.6,1.2,.2,"metal")
    s.tag("芯片焊盘",(*coords[0],.75));s.tag("接线孔 · 通断实测映射",(-8,4.5,.75))
def switch(s):
    s.box(0,0,0,13,19,10,"red");s.box(0,0,5.5,14,20,1.6,"metal")
    s.cyl(0,0,6,3.6,7,"steel");s.cyl(0,0,7,5.8,1.8,"metal",6,3.7)
    s.tube((0,0,11),(0,1.7,15),1.7,"steel")
    blade0=[(-1.8,1.1,15),(1.8,1.1,15),(1.8,2.5,15),(-1.8,2.5,15)]
    blade1=[(-2.4,4.4,24),(2.4,4.4,24),(2.4,5.8,24),(-2.4,5.8,24)]
    s.face(blade0[::-1],"metal");s.face(blade1,"metal")
    for i in range(4):s.face([blade0[i-1],blade0[i],blade1[i],blade1[i-1]],"metal")
    for x in [-3.7,3.7]:
        for y in [-5.5,0,5.5]:s.box(x,y,-7.3,1.4,2.8,5,"metal")
    s.tag("六脚 · 两组三脚",(-3.7,-5.5,-9.8),"bottom");s.tag("中列候选公共端 · 量通断",(3.7,0,-9.8),"bottom");s.tag("两档拨柄",(0,5,24))
def button(s,col):
    s.cyl(0,0,-7,4.6,9,"black");s.cyl(0,0,1,7.8,2,"metal");s.cyl(0,0,3,5.8,3.5,col)
    for x in [-2.2,2.2]:s.box(x,0,-8.9,1.3,2.2,4,"metal")
    s.tag("无锁按帽",(0,0,6.6));s.tag("两只触点",(2.2,0,-11))
def bnc_end(s,x,y,z,axis,gender):
    a=(x,y,z);v=unit(axis);point=lambda d:plus(a,mul(v,d))
    s.tube(point(0),point(6),3.2,"metal")
    s.tube(point(5),point(12),4.4 if gender=="male" else 3.7,"steel",16,2.65)
    s.tube(point(6),point(11.1),2.55,"cream",14,.8)
    if gender=="male":s.tube(point(6),point(12),.57,"gold",10)
    else:
        s.tube(point(6),point(10.5),.75,"gold",10,.42)
        v2=unit(cross(v,(0,0,1)) if abs(v[2])<.9 else (1,0,0))
        s.tube(plus(point(8.8),mul(v2,-4.35)),plus(point(8.8),mul(v2,4.35)),.65,"metal",8)
def plug(s,path,kind):
    s.wire(path,1.25,"black");ends=[]
    for end,near in [(path[0],path[1]),(path[-1],path[-2])]:
        v=unit(sub(end,near));ends.append(v)
        if kind=="rg58":bnc_end(s,*end,v,"male")
        if kind=="sma":
            p=plus(end,mul(v,5));s.tube(end,p,2.4,"gold",6);s.tube(p,plus(end,mul(v,9)),2.1,"gold",12,1.2)
            if end==path[0]:s.tube(p,plus(end,mul(v,9.3)),.4,"gold",8)
    s.tag("接头 A",plus(path[0],mul(ends[0],8)));s.tag("接头 B",plus(path[-1],mul(ends[-1],8)))
def lead(s,sh):
    col="red" if sh.endswith("R") else "black"
    path=[(-24,8,0),(-18,0,0),(-8,-5,0),(4,-6,0),(14,-3,0),(21,4,0)]
    if sh.startswith("wire"):
        s.wire(path,1.15,col);s.tube(path[0],(-27.6,12.5,0),.58,"copper");s.tag("剥开后的多股芯",(-27,11.5,0));s.tag("绝缘皮",(2,-6,0))
    else:
        s.wire(path,1,col);s.box(-24,8,0,3,8,3,"black");s.box(-24,14,0,.8,6,.8,"gold")
        s.box(21,6,0,3.3,9,3.3,"black");s.box(21,10.58,0,1.4,.25,1.4,"grey")
        s.tag("公针",(-24,15,0));s.tag("母端孔",(21,10.4,0))
def winding(s,radius,wire,turns,col,width=0):
    pts=[(radius*cos(i*2*pi/20),radius*sin(i*2*pi/20),width*i/(turns*20)) for i in range(turns*20+1)]
    s.wire(pts,wire,col,6);return pts[-1]

