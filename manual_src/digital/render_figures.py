"""Render the wiring diagrams. Keep the source photo orientation from ST UM2407 Rev 6."""
from pathlib import Path
from PIL import Image as PIL,ImageOps
from io import BytesIO
import json,base64,math,textwrap,html
D=Path(__file__).parent
F=json.loads((D/'figures.json').read_text(encoding='utf8'))
def h(x): return html.escape(str(x))
navy='#142C43'; green='#007A70'; orange='#B24721'; pale='#E5F2EF'; grey='#52687A';white='#FFFFFF'; blue='#16608C'; line='#B1C4CE'
font="Microsoft YaHei, Noto Sans CJK SC, sans-serif"
def width(s): return sum(1 if ord(c)>255 else .58 for c in str(s))
def tx(x,y,s,z=17,c=navy,b=True,w=None,anchor='start'):
 if w: z=min(z,w/max(1,width(s)))
 return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{z:.1f}" fill="{c}" font-weight="{700 if b else 400}" text-anchor="{anchor}">{h(s)}</text>'
def rect(x,y,w,hh,fill,stroke='none',r=8,sw=1):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,stroke=navy,sw=3,fill='none',dash=''):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}"/>'
def circle(x,y,r,fill,stroke='none',sw=1):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def num(x,y,n):
 return circle(x,y,14,green)+tx(x,y+5,n,14,white,True,anchor='middle')
def cropimg(name,box,x,y,w,hh):
 img=PIL.open(D/name).convert('RGB')
 if name=='lcd-back.png':
  img=ImageOps.colorize(ImageOps.grayscale(img).point(lambda v:max(0,min(255,(v-185)*255/70))), '#294452', '#ffffff')
 f=BytesIO(); img.save(f,format='JPEG',quality=90)
 uri='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
 return f'<image x="{x}" y="{y}" width="{w}" height="{hh}" preserveAspectRatio="none" xlink:href="{uri}"/>'
def stack_box(x,y,w,lines):
 out=rect(x,y,w,183,'#F0F5F7',line); step=39 if len(lines)==4 else 47
 for j,s in enumerate(lines): out+=rect(x+8,y+12+j*step,w-16,step-4,white,r=4)+tx(x+16,y+12+j*step+step*.66,s,18,navy,True,w-32)
 return out
def marker(x,y,xx,yy,label,sub):
 return circle(x,y,8,'none',orange,3)+path(f'M{x+9} {y} L{xx-15} {yy-6} H{xx-5}',orange,2)+tx(xx,yy,label,20,navy,True,350)+tx(xx,yy+26,sub,15,grey,False,350)
def photos(f):
 k,title,*a=f
 out=cropimg('st-board.png',(236,212,491,745),36,48,129,266)
 if 'LD5' in a:
  out+=marker(126,55,228,89,a[0],a[1])+marker(155,76,228,182,a[2],a[3])
 else:
  out+=marker(126,55,228,89,a[0],a[1])+marker(114,303,228,202,a[2],a[3])
 return out,'ST UM2407 Rev 6 图 4 局部 · MB1364 系列顶视，外观以手上板号为准'
def jumper(f):
 ispc=f[2]=='PC'; selected=0 if ispc else 3
 name='st-pc.png' if ispc else 'st-chgr.png'
 box=(379,176,491,269) if ispc else (380,540,491,633)
 out=cropimg(name,box,23,66,215,172)
 out+=tx(25,257,'官方板图局部',14,grey)
 out+=path('M35 279 l17 -8 47 0 -15 8 z',navy,1,'#626E76')+path('M35 279 h49 v26 h-49 z',navy,1,'#303D46')+path('M84 279 l15 -8 v25 l-15 9 z',navy,1,'#182630')
 out+=rect(42,286,9,10,'#111B20',r=1)+rect(66,286,9,10,'#111B20',r=1)+tx(110,290,'帽底有两个孔',13,grey,False,130)
 out+=rect(273,49,352,250,'#F4F7F8',line)
 for i,s in enumerate(['STLINK','VIN','EXT','CHGR']):
  y=78+i*52;out+=tx(287,y+6,s,16,navy,True)
  out+=rect(397,y-12,94,26,'#CBD7D9',r=3)
  if i==selected:
   out+=path(f'M397 {y-9} l11 -8 h79 l-11 8 z',navy,1,'#687983')+rect(397,y-9,80,24,'#26343D',navy,2)+path(f'M477 {y-9} l11 -8 v25 l-11 7 z',navy,1,'#0E1C29')
   out+=rect(391,y-21,103,40,'none',orange,3,3)+tx(506,y+5,'← 黑帽横盖',13,orange,True,110)
  else:
   for j in range(2):
    px=414+j*40;out+=rect(px,y-10,8,19,'#C7A74E','#755B27',1)+path(f'M{px} {y-10} l4 -4 h8 l-4 4 z','#737163',1,'#EEE0A5')
  out+=tx(357,y+5,f'{i*2+1}/{i*2+2}',12,grey,False,36)
 return out,'ST UM2407 Rev 6 图 '+('10 · JP2 [1–2] STLINK' if ispc else '13 · JP2 [7–8] CHGR')+'；右侧为顶视针位放大示意'
def lcd(f):
 out=cropimg('lcd-back.png',(0,40,1007,676),25,78,342,209)
 out+=path('M74 211 L63 231 L35 251',orange,2)+circle(73,213,15,'none',orange,3)
 for i,s in enumerate(['VCC','GND','DIN','CLK','CS','DC','RST','BL']):
  y=62+i*30;out+=circle(410,y,10,green if i<2 else navy)+tx(410,y+4,str(i+1),11,white,True,anchor='middle')+tx(437,y+6,s,16)
 out+=tx(23,308,f[2],14,green,True,330)+tx(437,312,f[3],12,grey,False,189)
 return out,'微雪 18366 原厂原理图第 2 页背面丝印，局部提高对比度 · J2 白座；J1 八孔'
def mapping(f):
 out=''
 for j,(name,holes) in enumerate([(f[2],f[3]),(f[4],f[5])]):
  if not name:continue
  xx=45+302*j if f[4] else 150
  out+=tx(xx,60,name+' · CN1 在上方 ↑',16,blue)
  nrow=min({'CN7':10,'CN8':8,'CN9':13,'CN10':17}[name],max(5,max(v[0] for v in holes)//2+2))
  step=min(26,214/nrow);y0=84;out+=rect(xx+13,y0-11,80,step*(nrow-1)+26,'#253D4D',r=6)
  out+=tx(xx+34,75,'左',11,grey)+tx(xx+72,75,'右',11,grey)
  mapping=dict(holes)
  for row in range(nrow):
   for col in range(2):
    pin=row*2+col+1;x=xx+34+39*col;y=y0+step*row
    colr=orange if pin in mapping else '#DDE6E8'
    out+=rect(x-10,y-6,21,12,colr,r=1)+tx(x,y+4,str(pin),10,white if pin in mapping else navy,True,anchor='middle')
    if pin in mapping:out+=tx(xx+103,y+5,f'{pin}  {mapping[pin]}',15,orange,True,145)
  out+=tx(xx+12,300,'每组从首行重新数',13,grey,False)
 return out,'ST UM2407 Rev 6 图 16、表 18–21 · 黑色母排从板顶往下看；橙色格为本步孔位'
def split(f):
 out=rect(28,125,126,70,'#E3EEF3',line)+tx(38,166,f[2],18,navy,True,109)
 out+=path('M154 161 H280 L385 96 H461 M280 161 L385 228 H462',orange,7)
 out+=path('M238 161 H302',navy,22)+tx(202,208,'热缩管包严焊点',15,grey)
 out+=circle(463,95,8,orange)+circle(463,228,8,orange)
 out+=tx(307,64,f[3],17,navy,True,315)+tx(309,265,f[4],16,navy,True,308)
 if len(f) > 5:
  out+=path('M35 296 H154',navy,6)+circle(35,296,6,navy)+circle(154,296,6,navy)+tx(174,303,f[5],16,navy,True,440)
 return out,'接线示意 · 分支完全离板制作，断电逐支查导通'
def caps(f):
 out=''
 for i,(label,sub,n) in enumerate([('JP2 · 电源来源','STLINK 顶排 1–2',2),('JP5 · 芯片供电','3V3 档 1–2',3),('JP4 · IDD','两针均被帽跨住',2)]):
  x=17+210*i
  out+=rect(x,67,197,208,'#F3F7F8',line)+tx(x+12,105,label,18,navy,True,170)
  for k in range(n):
   xx=x+31+k*50
   out+=rect(xx,148,15,28,'#DBB46C',navy,2)+tx(xx+7,203,str(k+1),16,navy,True,anchor='middle')
  out+=rect(x+24,141,81,38,'#263A46',navy,4)+rect(x+29,146,71,11,'#617987',r=2)
  out+=tx(x+12,249,sub,17,green,True,176)
 return out,'针号关系为示意，各帽方向以实物丝印为准 · ST UM2407 Rev 6 表 4、图 4'
def bnc(f):
 out=''
 for i,label in enumerate(f[2:]):
  x=25+205*i
  out+=num(x+15,73,i+1)
  if i==0:
   out+=rect(x+5,106,174,80,'#293E50')+rect(x+25,124,131,30,white)+tx(x+40,146,'OUTPUT  OFF',16,navy,True,113)
  else:
   out+=path(f'M{x+2} 155 H{x+43}',navy,15)+rect(x+41,133,67,44,'#A6B1B7',navy,5)+rect(x+97,129,44,52,'#788993',navy,3)
   for j in range(4):out+=path(f'M{x+103+j*9} 136 v37',white,2)
   out+=rect(x+141,141,35,28,'#B4C3CC',navy,2)
   out+=path(f'M{x+131} 112 q-34 -35 -52 0 l-3 -9' if i==1 else f'M{x+69} 202 h-48 l12 -7',orange,4)
  out+=tx(x,248,label,16,navy,True,184)
 return out,'BNC 解锁动作示意 · 操作前信号源两个输出都应为 OFF'
def button(f):
 out=''
 for i in range(2):
  x=150+300*i;y=164
  out+=rect(x-51,y-8,102,72,'#778A95',navy,3)+rect(x-64,y-19,128,21,'#455869',r=8)
  out+=rect(x-44,y-47,88,34,'#B34229' if i==0 else '#253343',r=10)
  out+=path(f'M{x-28} {y+62} v29 M{x+28} {y+62} v29',navy,6)
  out+=tx(x,78,f[2+i],19,navy,True,anchor='middle')+tx(x,289,'按住响  /  松手停',16,grey,False,anchor='middle')
 return out,'PBS-11B 双焊片按钮操作示意 · 两个焊片本身没有正负之分'
def screen(f):
 out=rect(45,55,560,227,'#192B37',navy,11)+rect(62,69,522,196,'#123B43',r=2)
 out+=tx(77,101,f[2],23,'#B6F1E0')
 for j in range(6):out+=path(f'M82 {126+j*20} H556','#31545A',1)
 for j in range(11):out+=path(f'M{82+j*46} 126 V228','#31545A',1)
 if 'FFT' in f[2]:
  for x,ht in [(113,65),(164,35),(219,18)]:out+=path(f'M{x} 226 v-{ht}','#62DDD0',7)
 elif 'LOCK' in f[2] or 'HOLD' in f[2]:
  pts=' '.join(f'{82+v:.0f},{179-34*math.sin(v*math.pi/75):.1f}' for v in range(471))
  out+=f'<polyline points="{pts}" fill="none" stroke="#60E8D9" stroke-width="3"/>'
 out+=tx(85,249,f[3],15,white,True,451)+tx(46,308,f[4],16,grey,False,570)
 return out,'屏幕示意 · 数值与波形形状以实际采样为准'
def term(f):
 lines=f[2];out=rect(27,58,592,213,'#172F43',r=11)+rect(27,58,592,30,'#284A60',r=9)
 for j,c in enumerate(['#E9A06D','#BDCED2','#96D1B6']):out+=circle(46+j*15,74,4,c)
 out+=tx(104,79,'操作终端',12,white,True)
 for i,s in enumerate(lines):
  out+=tx(45,121+i*39,('> ' if not s.startswith('  ') and i==0 else '')+s,17,'#F4F7F2',False,558)
 out+=tx(33,307,f[3],17,grey,True,580)
 return out,'窗口示意 · 输入命令后按回车；只把示例中的端口和实测值换成本机信息'
def table(f):
 return stack_box(22,72,295,f[2])+stack_box(332,72,295,f[3]),'两栏逐项对照 · 记录栏填入自己这次的检查结果'
def diagram(f):
 out=''
 for i in range(3):
  x=20+i*208
  out+=num(x+16,78,i+1)+rect(x,103,190,128,'#EBF2F5',line,8)
  out+=tx(x+12,151,f[2+i*2],18,blue,True,166)+tx(x+12,192,f[3+i*2],15,navy,False,166)
  if i<2:out+=path(f'M{x+194} 166 h9 m-5 -5 l5 5 -5 5',green,2)
 return out,'按箭头顺序观察实际端口、文件或读数'
def ui(f):
 out=rect(30,62,593,203,'#EFF4F6',line)+rect(30,62,593,37,'#284A60')+tx(45,87,'设备管理器',17,white)
 out+=tx(64,140,'⌄ '+f[2],18)+rect(71,157,527,46,'#D4EBE5',r=5)+tx(84,186,f[3],16,navy,True,499)+tx(53,300,f[4],17,green)
 return out,'Windows 设备管理器界面示意 · 端口号由各自电脑分配'
def pair(f):
 out=rect(27,95,295,95,'#D7E9F3',blue)+rect(323,95,295,95,pale,green)
 out+=tx(49,125,'31                                    16',15,grey)+tx(345,125,'15                                      0',15,grey)
 out+=tx(55,167,f[2],21)+tx(352,167,f[3],21)+tx(65,255,f[4],20,green)
 return out,'一个 32 位字装两路原始码 · 导出 CSV 的列顺序为 CH1 在前'
def wave(f):
 out=path('M34 162 H614',grey,2,dash='7 5');pts=' '.join(f'{42+i},{161-59*math.sin(i*math.pi/95):.1f}' for i in range(560))
 out+=f'<polyline points="{pts}" fill="none" stroke="{green}" stroke-width="4"/>'
 for x in [232,422]:out+=circle(x,161,6,orange)+path(f'M{x} 170 V243',orange,2,dash='4 4')
 out+=path('M232 235 H422',orange,3)+tx(250,266,'一个周期',18,orange)
 out+=tx(318,78,f[2],17,navy)+tx(40,307,f[4],16,grey)
 return out,'触发机制示意 · 波形和时间间距是教学示意'
func={'caps':caps,'board':photos,'jp':jumper,'lcd':lcd,'map':mapping,'split':split,'bnc':bnc,'button':button,'screen':screen,'term':term,'table':table,'diagram':diagram,'ui':ui,'pair':pair,'wave':wave}
for i,f in enumerate(F,1):
 art,foot=func[f[0]](f)
 svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="650" height="350" viewBox="0 0 650 350">'+rect(0,0,650,350,'#FFFFFF',line,5)+tx(19,29,f[1],19,navy,True,610)+art+path('M17 322 H633',line,1)+tx(18,340,foot,11,grey,False,616)+'</svg>'
 (D/f'D{i:02}.svg').write_text(svg,encoding='utf8')
