"""Rebuild the 232-page mobile edition from the published 204-page PDF.

Usage on Windows
    python mobile_manual.py original_204.pdf new_232.pdf

Requires PyMuPDF >= 1.24.2 and ReportLab, plus Microsoft YaHei normal and bold.
The base must be the 204-page issue with its diagrams, page-number font,
3D annotations and both attachments already installed. The source PDF remains
untouched. A changed page-number encoding requires a review before release.
"""
# Archived generator, retained for page-to-page comparison.
if __name__=="__main__":
    raise SystemExit("历史版只供查阅。当前手册入口为 E-2-Scope/manual_src/field_pdf.py。")

import argparse
from pathlib import Path
import io, math, re
import pymupdf as p
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('input_pdf',type=Path)
parser.add_argument('output_pdf',type=Path)
args=parser.parse_args()
src=args.input_pdf
if src.resolve()==args.output_pdf.resolve():
 raise ValueError("Use a separate output file")
orig=p.open(src)
W,H=orig[0].rect.width,orig[0].rect.height
for k,path in [('R','msyh.ttc'),('B','msyhbd.ttc')]:
 pm.registerFont(TTFont(k,f'C:/Windows/Fonts/{path}',subfontIndex=0))
ink='#14353D';teal='#07585D';tq='#006D66';gray='#49636B';pale='#E9F5F2';lt='#F3F7F8';line='#D1E2E3';orange='#9A431D';warm='#FFF0DF';white='#FFFFFF';blue='#285877';dark='#0A4048'
links=[];form=[];titles=[];rm={};miss=set();url='https://github.com/PFFaa/E-2-Scope'
page=0
def box(x,y,w,h,color,r=9,outline=''):
 c.setFillColor(C(color));c.setLineWidth(0.85)
 if outline:c.setStrokeColor(C(outline))
 c.roundRect(x,H-y-h,w,h,r,stroke=bool(outline),fill=True)
def txt(x,y,s,size=17,col=ink,font='R',maxw=None,align='l'):
 if maxw is None: maxw=W-x-20
 w=pm.stringWidth(s,font,size)
 if w>maxw+0.1:raise ValueError((page,s,round(w),maxw))
 for a in s:
  if not pm.getFont(font).face.charToGlyph.get(ord(a)):miss.add(a)
 c.setFont(font,size);c.setFillColor(C(col));func={'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align];func(x,H-y,s)
def fit(x,y,s,w,size=17,col=ink,font='R',minimum=14):
 f=min(size,w/pm.stringWidth(s,font,1))
 if f<minimum:raise ValueError((page,s,round(f,2),'too small'))
 txt(x,y,s,f,col,font,w)
def center(x,y,s,size,col,font,w):
 txt(x,y,s,size,col,font,w,'c')
def link(x,y,w,h,target):
 links.append((page,(x,y,x+w,y+h),target))
def btn(x,y,w,h,label,target,color=teal,fg=white,size=16):
 box(x,y,w,h,color,7);center(x+w/2,y+h/2+.36*size,label,size,fg,'B',w-7)
 link(x,y,w,h,target)
def head(n,sec,title,sub):
 global page
 page=n;titles.append((n,title))
 box(0,0,W,8,tq,0)
 txt(37,40,'E-2-SCOPE',16,teal,'B')
 txt(160,40,sec,15,gray,'B')
 btn(438,18,120,33,'章节目录  2' if n==205 else '回到导航  205',2 if n==205 else 205,pale,teal,14)
 fit(35,94,title,527,32,ink,'B',25)
 fit(37,129,sub,523,16,gray)
def foot(prev=None,nxt=None,label='',dest=None):
 btn(36,769,117,43,'上页  '+str(prev or page-1),prev or page-1,lt,teal,15)
 btn(161,769,218,43,label or '查看全部测试  213',dest or 213,teal,white,16)
 btn(387,769,101,43,'下页  '+str(nxt or page+1),nxt or page+1,lt,teal,15)
 txt(506,796,str(page),20,teal,'B')
 c.showPage()
def row(y,title,details,target=None,h=91,tone='a'):
 bg,fg={'a':(lt,blue),'b':(pale,tq),'c':(warm,orange)}[tone]
 box(36,y,523,h,bg)
 if target:btn(452,y+11,94,36,('开仓库' if type(target)==str else '第 %s 页'%target),target,fg,white,15)
 fit(52,y+33,title,388 if target else 488,20,fg,'B',16)
 for j,detail in enumerate(details if isinstance(details,list) else [details]):
  fit(52,y+64+j*25,detail,489,17,ink,'R',14.4)
def card(n,sec,title,lead,data,tail='',footkw={}):
 head(n,sec,title,lead);y=152
 for title,detail,target,tone in data:
  h=(101 if isinstance(detail,list) and len(detail)>1 else 77)
  row(y,title,detail,target,h,tone);y+=h+6
 if tail:
  if 762-y<30: raise ValueError((n,'no tail room',754-y))
  fit(38,y+26,tail,520,16,orange,'B',14)
 assert y<=767,(n,y)
 foot(**footkw)
def field(x,y,w,h,key,desc,checkbox=False,maxlen=12):
 form.append((page,(x,y,x+w,y+h),f'P{page}_{key}',desc,checkbox,maxlen))
def note(y,s):
 box(36,y,523,42,warm,7)
 fit(49,y+27,s,496,16,orange,'B',14)
def drawpages():
 head(205,'三个人共用的操作手册','这次从哪一步接着做？','点深色按钮跳页。手机预览不能跳时，直接输入按钮上的页码。')
 row(148,'先看周五每个人做什么','12 月 13 日的照片里，屏幕后面的线已插好，主板上只试接了一部分。',206,85,'b')
 for j,(lab,d) in enumerate([('查原来各章的插图',2),('找针脚，接好屏幕',207),('在电脑上准备程序',208),('焊接后先检查电压',209),('插主板前量六组电压',210),('黑屏或找不到主板',211),('有波形但读数不对',212),('看十六组实测计划',213)]):
  x=36+(j%2)*267;y=248+(j//2)*69
  box(x,y,256,59,lt,7);fit(x+12,y+35,lab,181,16,ink,'B',14)
  btn(x+200,y+8,48,43,str(d),d,teal,white,15);link(x,y,196,59,d)
 row(530,'只拿到 PDF，也能取出程序','电脑打开第 1 页的附件。点 ZIP 文件旁的保存按钮，就能看到压缩包。',1,85,'b')
 row(626,'附件被聊天软件挡住了？',['用电脑点右边的按钮。网页顶部能看到 PFFaa / E-2-Scope。','点 Code 里的 Download ZIP。解压后能看到「整机操作包」。'],url,111,'a')
 foot(prev=1,label='看实测安排  213',dest=213)
 card(206,'12 月 14 日至 18 日','周五一起做，平时有空再准备','本周争取接好屏、写好程序，完成大部分焊接。周二至周四不用进实验室。',[
 ('有空时，李中天先在电脑上试开工具','用第 208 页的办法打开文字窗口。看见两行成功提示，电脑就备好了。',208,'a'),
 ('周五开始时，三人先看实物','对照第 37 至 40 页检查桌上这块板。灯已灭，网线方口朝自己。',37,'b'),
 ('唐宽侖负责焊接',['用第 36 页的照片查练习板。焊点之间没有多余的锡连着。','按第 61 页开始的图放零件。每做完一组就有一页图可以对照。'],61,'a'),
 ('潘榕负责主板、小屏和按钮',['用第 207 页检查屏线。八个名字都能对上主板的孔。','按第 208 页写入程序。按黑钮时，小屏上的图跟着变。'],207,'b'),
 ('李中天负责两边的复查与测量','对照第 52 页的三个电压。每个数都能在同一块板的照片中找到。',52,'a'),
 ('离开前一起看最后做对的那一步','用手机发一张实物照到群里。写清页码、看到什么、下次从哪里接着做。',209,'c')], '时间不够就从最后通过的一页接着做。第 210 页没查完，先别把信号线插进主板。')
 card(207,'潘榕接线，李中天复查','屏幕背后的线已经插好了','先照第 37 至 39 页断电。主板上的小 USB 口空着，圆形信号线也已取下。',[
 ('用第 40 页的图摆正主板','大方口朝自己。板上印着 CN1 的小 USB 口在远端，接电脑用。',40,'a'),
 ('用第 41 页的图检查黑色小帽',['JP2 是 CN1 旁边选电源的一组针。小帽底下两个孔能连通两根针。','电脑供电时，小帽横跨写着 STLINK 的 1、2 两针。'],41,'b'),
 ('用会响的万用表找八个线头',['照第 44 页碰屏背的小金属环。只碰到另一头同一根线时表才响。','纸签写金属环旁的字。八个名字要各有一个，不能靠颜色猜。'],44,'a'),
 ('用第 45 页的图查红色分线','同一个电源孔只插一根针。标着 V0 的支线以后给前端供电，现在包好。',45,'b'),
 ('用第 46 至 48 页的图核对每根线','前四根送电和数据，后四根控制屏幕。八根线的两头都能对上名字。',46,'a'),
 ('用第 49 至 50 页的图核对按钮','红钮暂停画面，黑钮切换画面。两个按钮各有一根线回到同一个地孔。',49,'b')], '已经接好的线只核对一次。第 104、113、118、119 页是复查同一组线。')
 card(208,'潘榕操作，李中天看结果','把程序写进这块白色主板','用 64 位 Windows 电脑。已经写过的板，先保留原有程序和校准记录。',[
 ('用电脑打开本书的附件面板','点左侧回形针图标。列表里有 E2-Scope-kit.zip 和 e2scope.hex。',1,'a'),
 ('用右键把保存的压缩包全部解压','新文件夹里能看到「打开操作终端.cmd」和「写入主板.cmd」。',205,'b'),
 ('双击「打开操作终端.cmd」',['第一次会自动解开随包工具。窗口里有 E2-Scope ready 和','HEX validated。第二句表示检查过要写入的程序文件。'],51,'a'),
 ('用第 52 页的图检查三处电压',['前端还没接，屏和按钮已经查好。三处都接近 3.3 伏才继续。','量完拔掉电脑线。主板灯灭后，收起测量线。'],52,'b'),
 ('按第 53 页双击「写入主板.cmd」','电脑只连这一块板。等到写入后的检查成功，窗口不再显示写入进度。',53,'a'),
 ('用第 54 至 60 页的图试屏和按钮','小屏左上有 RUN。红钮能暂停，黑钮能换图。只亮白光就去第 211 页。',54,'b')], '两种写入方法选一种即可。程序正在写入时别拔线。')

 card(209,'唐宽侖焊接，李中天复查','焊完这一段，再给小板送电','前端板就是接收圆形插口信号的小板。先把它和白色主板分开。',[
 ('用第 61 至 78 页的格子图放零件','每颗带圆点的芯片都和图朝同一边。放错的先不焊。',61,'a'),
 ('用第 79 至 102 页的图核对焊线','每条短线两端的小孔都能在图里找到。相邻的焊点没有多余的锡连着。',79,'b'),
 ('用第 103 至 120 页的图接面板线','两只圆形输入口各有自己的线。拨动左边的开关，右路不会跟着变。',103,'a'),
 ('用第 121 页的图检查供电接法',['台式电源输出关闭。红夹接供电点 V0，黑夹接公共零伏点 G0。','主板供电分线、两根信号插头和发生器都已断开。'],121,'b'),
 ('用台式电源单独给小板供电',['第 121 页设为 3.30 伏，电流上限设为 30 毫安。','电压稳定在 3.30 伏才继续。电源提示限流就关输出。'],121,'c'),
 ('用万用表量第 122 页的两处电压','两处约为 1.32 伏和 1.65 伏。再做第 123 至 126 页，结束时两夹已撤走。',122,'a')], '台式电源和主板供电分线不能同时接到前端板。')
 head(210,'三人一起看这六行','两根信号线现在能插了吗？','先把两个插头留在主板外。每格填两次读数，顺序是最低电压、最高电压。')
 row(151,'用万用表找出这块板自己的上限',['第 127 页量采样电源 VDDA 和参考电压 VREFP，都应接近 3.3 伏。','把其中较低的电压记作 L。下表用它判断主板能不能接收信号。'],127,108,'a')
 txt(41,293,'电压（伏）',16,ink,'B')
 for i,(name,k) in enumerate([('VDDA','vdda'),('VREFP','ref'),('L','limit')]):
  x=[158,309,470][i];txt(x,293,name,15,gray,'B');field([214,372,489][i],270,64,30,k,name+' (V)',maxlen=6)
 for j,(lab,target) in enumerate([('按第 128 页量宽档，输入 5.00 伏',128),('按第 129 页量小档，先降低输入',129)]):
  btn(36+267*j,316,256,40,lab,target,teal,white,14)
 for x,name in [(38,'插口实测峰峰值'),(212,'第一路最低 / 最高'),(392,'第二路最低 / 最高')]:txt(x,389,name,16,gray,'B')
 for i,lab in enumerate(['宽档   5.00 伏','小档   50 毫伏','小档   100 毫伏']):
  y=402+i*52;box(36,y,523,48,lt if i%2==0 else pale,5);txt(48,y+30,lab,17,ink,'B')
  for j,x in enumerate([209,293,386,470]):
   field(x,y+6,76,36,f'test{i}_{j}',f'Range {i+1} CH{1+j//2} {["min","max"][j%2]} (V)',maxlen=7)
 fit(38,583,'表内电压都填伏。宽档用 1 kHz，小档两行依次用 1 kHz、10 kHz。',520,16,gray)
 row(599,'六组波形都合格才翻到第 130 页',['每组最低值都大于 0 伏，最高值都小于 L，波的顶和底都没削平。','先关信号，再按图断掉主板的电。灯灭后才插两根信号线。'],130,108,'c')
 fit(40,738,'哪一格没有把握，就让两根线留在板外。换探头位置前要关掉发生器输出。',518,16,orange,'B')
 foot()
 card(211,'从眼前的现象找原因','写不进去，或者屏幕不亮','先找到对应的一行。要动小帽、线头或插头前，先按第 37 至 39 页断电。',[
 ('主板红灯 LD6 亮，或者电压掉下去','拔掉主板 CN1 上的供电线。灯灭后，按第 52 页检查哪里碰到邻针。',52,'c'),
 ('文字窗口打不开，或找不到程序','用资源管理器打开解压后的文件夹。第 51 页有入口的名字。',51,'a'),
 ('电脑提示找不到主板','用设备管理器找 ST-LINK 下载器。找不到先换一根数据线。',53,'b'),
 ('只有白光，没有 RUN 字样',['用第 47 页的图找屏幕上选中、切换命令、复位三根线。','它们的纸签应写 CS、DC、RST。前四根回第 46 页查。'],47,'a'),
 ('整个屏幕都是黑的','对照第 119 页看屏背标 BL 的线。它控制背光，另一头接 CN10 的 2 号孔。',119,'b'),
 ('只能接电脑开机，换充电头就没反应',['用第 59 页的图检查断电主板上选电源的小帽 JP2。','用 5 伏充电头时，帽子横跨 CHGR 的 7、8 两针。'],59,'a')], '只要调换过线，重新按第 48 至 52 页检查。看到程序文字才能试按钮。')
 card(212,'从眼前的现象找原因','屏幕上有字，数字却不对','先看实验室示波器，再看作品的小屏。两台仪器应当同时看同一个输入口。',[
 ('小屏停在 HOLD，波形不动','短按一次红钮。左上角回到 RUN，屏幕就会继续更新。',56,'b'),
 ('小屏显示 WAIT，等不到波形',['用第 151 页的图检查作品第一路 CH1。参考仪上应先有完整的波。','没接信号时，小屏显示 WAIT 很正常。'],151,'a'),
 ('波形顶端被削平，或者忽然大了很多','用发生器的输出键关掉信号。面板显示 OFF 才能换档，小档只接小信号。',129,'c'),
 ('拨了开关，小屏的 W 和 SM 没有变','按第 136 页断电检查两根线。宽档 W 时表不响，小档 SM 时表会响。',136,'a'),
 ('电脑算的结果和屏幕不一致','按第 138 页在暂停时保存。照片显示 HOLD，文件里板号与实物一致。',138,'b'),
 ('读数一直大一点或小一点',['按第 143 页查看主板记住的换算结果。八行都应显示 MEASURED。','用第 144 页另一个电压验证。偏差还在就保留这次读数。'],143,'a')], '改过接线、程序或校准数据后，按第 231 页再量受影响的项目。')
 head(213,'全部十六组都要实测','先测哪一组？','点编号看记录表。表上的按钮能跳到接线图和操作步骤。空着的格子都还要测。')
 for i,(date,lab,codes,first) in enumerate([
 ('1 月 8 日','四个基础波形',['B1','B2','B3','B4'],215),
 ('1 月 8 至 9 日','高频和微小信号',['H1','H2','S1','S2'],219),
 ('1 月 11 至 14 日','占空比、偏置和总有效值',['D1','D2','R1','R2'],223),
 ('1 月 15 日','切换频谱后读两座峰',['F1','F2'],227),
 ('1 月 15 日','两路一起看，量相位差',['P1','P2'],229)]):
  y=149+94*i;box(36,y,523,86,pale if i%2==0 else lt)
  txt(52,y+30,date,15,gray,'B');fit(52,y+64,lab,212,17,ink,'B')
  for j,code in enumerate(codes):btn(275+j*69,y+17,61,51,code,first+j,teal if i%2==0 else blue,white,18)
 fit(38,645,'12 月 19 日至 1 月 7 日先准备考试。1 月 8 日先补完接线、校准和复查。',519,16,gray)
 fit(38,677,'提高部分四类都做。哪一组没通过，就保留当时的读数，在 1 月 16 至 20 日重测。',519,16,gray)
 btn(36,698,252,47,'怎样填写记录表   214',214,pale,teal)
 btn(298,698,260,47,'返修、装盒和提交   231',231,pale,teal)
 foot(label='核对八种校准结果  143',dest=143)
 card(214,'做每一组测试前先看这里','两个屏幕上的数怎样比较？','参考仪是实验室用来核对的示波器。它量作品插口的真实输入，小屏报作品的结果。',[
 ('先另存一份空白手册','用支持表单的阅读器填数字。保存后重开能看到刚填的数，才用它记录。',None,'a'),
 ('用第 151 页的图检查同一个插口',['发生器给作品送波形。参考仪通过 T 形接头看同一个输入。','相位测试用第 179 页，两路输出各用一只 T 形接头。'],151,'b'),
 ('用手机录下切换信号的过程','回看录像，从输入改变到波形稳定的秒数能读清。基础四组都要在 2 秒内。',161,'a'),
 ('用两块屏幕填写同一行的读数',['Hz 是每秒重复几次。峰峰值是波顶到波底相差几伏。','同一行要用同一单位。作品显示 0.050 伏时，毫伏栏填 50。'],153,'b'),
 ('用计算器算最后一栏',['写百分比时，先求两数差的大小，再除以参考读数的绝对值，乘 100。','写毫伏、度或百分点时，只取两数相差多少。参考值为零不能作除数。'],200,'a'),
 ('用照片编号对应这一次测量','照片名只用数字或英文字母。每次换新编号，出错的那张也保留。',215,'b')], '手机不能填就截图手写。电脑用 test_data/records.csv 记读数。')

 for idx,entry in enumerate(testlist):
  drawtest(idx,*entry)
 card(231,'1 月 16 至 20 日','换一位队友，再量一次','把一次没通过的记录放在旁边。每次只改一个地方，改完用原来的输入重测。',[
 ('用第 213 页的十六个编号查缺项','每组都应有两台仪器的读数和照片。保留原图，重测另起一行。',213,'a'),
 ('用第 184 至 186 页的接法查输入电阻',['这是判断作品会不会把输入电压拉低太多的测试。两路都要量宽、小档。','一共四个结果，每个至少 100 千欧。换线前关掉信号输出。'],184,'b'),
 ('用第 187 至 192 页的记录核对换算','请队友照记录复测一组。插口实测电压、当时的档位和读数都能找到。',187,'a'),
 ('用第 193 至 198 页检查装盒后的接线','盒盖合好，线没有压在螺柱下。两个圆形插口的名字仍看得清。',193,'b'),
 ('用第 199 页的方法撤掉电脑',['只用 5 伏充电头供电。开机两分钟内能操作，红钮能暂停，黑钮能切图。','第 157、164 页两组先复测。盒内接线变过的项目都要重测。'],199,'a'),
 ('用手机拍下装好盒的整机','照片能读出作品自己屏幕上的波形和数字，电脑不在供电或显示。',204,'b')], '装盒后再按第 213 页跑完十六组。别把之前没装盒时的照片当成最终结果。')
 card(232,'2027 年 1 月，以下均为北京时间','怎样确认交的是这台作品？','每周日 22 点前，每个人把本人周报提交到 Git。1 月 21 日一起核对最终材料。',[
 ('李中天用报告对照仓库版本','报告 PDF、.tex 和原图能打开。报告写明版本标签或完整提交编号。',url,'a'),
 ('唐宽侖用装好的作品对照图纸','两路插口、开关、供电方式和实物一致。改动过的接线能在图上找到。',193,'b'),
 ('潘榕用板号对照写入记录','主板照片对应这份程序。重新上电后能读到该板八组实测的校准数据。',143,'a'),
 ('三人用第 204 页核对报告和实物','材料写清实际分工、引用和辅助工具的使用情况。十六组结果都能回查。',204,'b'),
 ('1 月 22 日 18 点前申请预约并提交材料','预约申请和电子材料都有提交记录。预约确认时，作品版本就定下来了。',None,'c'),
 ('1 月 24 日 18 点前完成实测和个人答辩',['每人准备 5 至 8 分钟答辩。现场修改如需使用，整件作品只有一次，最多','15 分钟。仅登记队员现场操作，禁止使用 AI 或远程求助。'],203,'a')], '日期与材料按《第三届 E2 杯竞赛章程》。测量要求见本题第 2、3 节及附录 A。',dict(nxt=205,label='回到章节目录  2',dest=2))

testlist=[
('B1',157,'正弦波','200 Hz，1.00 伏峰峰值，中线在 0 伏。','宽档 W','sin','SINE','出现 WAIT 时先看参考仪上有没有波，再查作品第一路。'),
('B2',158,'方波','1 kHz，2.00 伏峰峰值，高平台占一半，中线在 0 伏。','宽档 W','sq','SQUARE','用参考仪看高平台和低平台的宽度。两段应一样长。'),
('B3',159,'三角波','10 kHz，4.00 伏峰峰值，中线在 0 伏。','宽档 W','tri','TRIANGLE','若出现一长一短的斜线，先看发生器的对称度是否为 50%。'),
('B4',160,'正弦波','50 kHz，0.50 伏峰峰值，中线在 0 伏。','宽档 W','sin','SINE','接着做第 161 页暂停和自动调节。第 162 页对照四组照片。'),
('H1',163,'高频正弦波','200 kHz，1.00 伏峰峰值，中线在 0 伏。','宽档 W','sin','','若作品显示的波变矮，回第 191 页查从哪里开始变矮。'),
('H2',164,'高频正弦波','500 kHz，1.00 伏峰峰值，中线在 0 伏。','宽档 W','sin','','幅度差很多时，先对照第 151 页检查参考仪输入档位。'),
('S1',165,'小信号正弦波','1 kHz，50 毫伏峰峰值，中线在 0 伏。','小档 SM','sin','','先关输出，确认单位是毫伏，再拨小档。信号太弱看第 167 页。'),
('S2',166,'小信号正弦波','10 kHz，100 毫伏峰峰值，中线在 0 伏。','小档 SM','sin','','第 168 页核对四组照片。下一组要先关输出，再拨回宽档。'),
('D1',169,'高平台占 20%','1 kHz 方波，2.00 伏峰峰值，偏置设为 0 伏。','宽档 W','d20','','20% 和 22% 相差 2 个百分点。表里不再除以 20。'),
('D2',170,'高平台占 75%','1 kHz 方波，2.00 伏峰峰值，偏置设为 0 伏。','宽档 W','d75','','如果读到约 25%，用参考仪确认测的是高平台所占的比例。'),
('R1',172,'正弦波向上移','1 kHz，2.00 伏峰峰值。把波的中线抬到 +1.00 伏。','宽档 W','sin','','用第 171 页的总有效值。只算变化部分，结果会偏小。'),
('R2',173,'三角波向下移','1 kHz，2.00 伏峰峰值。把波的中线移到 -0.50 伏。','宽档 W','tri','','两边的负号都要抄。按第 174 页检查差值单位。'),
('F1',175,'方波的两座峰','1 kHz 方波，2.00 伏峰峰值，高平台占一半，偏置为 0 伏。','宽档 W','spec','','理想第二峰约为第一峰的三分之一。用实测的比值判断。'),
('F2',177,'两个正弦波叠加','1 kHz、1.00 伏峰峰值，加上 3 kHz、0.50 伏峰峰值。','宽档 W','spec','','发生器内部相加，只开第一路。严禁用 T 形接头并接两个输出口。'),
('P1',182,'两条正弦波错开几度？','两路都设 1 kHz，每路 2.00 伏峰峰值，偏置为 0 伏。','两路宽档 W','phase','','先按第 179 页恢复两路独立输出，再做第 181 页的重合测试。'),
('P2',183,'两条正弦波错开几度？','两路都设 10 kHz，每路 2.00 伏峰峰值，偏置为 0 伏。','两路宽档 W','phase','','两条波必须同屏。按第 186 页检查相位和输入电阻的记录。')]
def wave(x,y,w,h,kind,code):
 box(x,y,w,h,dark,7)
 c.setLineWidth(.6);c.setStrokeColor(C('#3B656A'))
 for j in range(1,12):c.line(x+j*w/12,H-y-3,x+j*w/12,H-y-h+3)
 for j in range(1,6):c.line(x+3,H-y-j*h/6,x+w-3,H-y-j*h/6)
 if kind=='spec':
  for j,col,height in [(0,'#66E7D3',.72),(1,'#FFD88C',.24 if code=='F1' else .36)]:
   xx=x+w*(.28+.44*j);box(xx-3,y+h*(.75-height*.88),6,height*h*.88,col,2)
   center(xx,y+h-8,['1 kHz','3 kHz'][j],12,white,'B',74)
  return
 for k in range(2 if kind=='phase' else 1):
  c.setLineWidth(2.3);c.setStrokeColor(C(['#80EDDD','#FFD281'][k]))
  path=c.beginPath()
  for i in range(451):
   u=3*i/450; z=math.sin(2*math.pi*(u-.125*k))
   if kind.startswith('d') or kind=='sq':z=1 if u%1<{'sq':.5,'d20':.20,'d75':.75}[kind] else -1
   elif kind=='tri':z=2*math.asin(z)/math.pi
   elif code=='R1':z=(z+1)*.60
   if code=='R2':z=(z-.50)*.78
   (path.moveTo if not i else path.lineTo)(x+8+(w-16)*i/450,H-(y+h/2-z*h*.29))
  c.drawPath(path,stroke=1)
def drawtest(idx,code,ref,title,sub,mode,kind,shape,hint):
 cat=code[0]
 lab={'B':'基础波形','H':'提高一，高频和小信号','S':'提高一，高频和小信号','D':'提高二，占空比和电压','R':'提高二，占空比和电压','F':'提高三，频谱分析','P':'提高四，双路相位差'}[cat]
 head(idx+215,lab,code+'   '+title,sub)
 wave(36,149,218,96,kind,code)
 fit(39,268,'图上只是示例，按现场实测填写。',217,14,gray,'R',13)
 fit(276,171,'使用'+mode+'。先关输出。',280,17,teal,'B')
 btn(275,187,283,43,'看本组操作图   第 '+str(ref)+' 页',ref)
 aux={'R':(171,'参考仪怎么选'),'F':(176,'两峰怎样比'),'P':(179,'两路怎样接'),'S':(167,'信号太弱怎么办')}.get(cat,(151,'参考仪怎样接'))
 btn(275,236,283,36,aux[1]+'   第 '+str(aux[0])+' 页',aux[0],pale,teal,15)
 if cat in 'BHS':
  rows=[('频率  Hz','2%'),('峰峰值  '+('毫伏' if cat=='S' else '伏'),'10%' if cat=='S' else '5%')]
  criteria='屏上写 '+shape+'，能看到 2 至 5 个完整周期，波形不左右滚动。' if cat=='B' else '波形稳定，重复的部分在屏上停得住。两栏误差都不超过表中上限。'
  note2='从切换输入到稳定应在 2 秒内。' if cat=='B' else '每行先统一单位。频率若显示 kHz，先乘 1000 再填 Hz 栏。'
 elif cat=='D':
  rows=[('占空比  %','2 个百分点')];criteria='小屏 DUTY 表示每一圈里，高平台占了百分之多少。';note2='用两台仪器的百分数相减，填相差的百分点数。'
 elif cat=='R':
  rows=[('平均电压  伏','50 毫伏'),('总有效值  伏','5%')];criteria='小屏 DC 是平均电压。RMS 是包含这部分电压的总有效值。';note2='第一行用两数相差的伏数乘 1000。第二行算百分比。'
 elif cat=='F':
  rows=[('第一峰  Hz','2%'),('第二峰  Hz','2%'),('电压幅度比','10%')];criteria='从波形图短按一次黑钮。屏上有 FFT 字样，两座峰能分开。';note2='第二峰的电压幅度除以第一峰的电压幅度，才是小屏上的 RATIO。'
 else:
  rows=[('相位差  度','3 度')];criteria='小屏 PHASE 表示两条波错开的角度。两条波要同时清楚、稳定。';note2='取 0 至 180 度之间的较小夹角。练习可换角度，测评用现场给的角度。'
 fit(37,309,criteria,522,17,ink,'B')
 fit(37,338,note2,522,16,gray)
 box(36,356,523,37,teal,5)
 for x,label in [(48,'项目与单位'),(191,'参考仪'),(292,'小屏'),(378,'误差'),(470,'上限')]:txt(x,381,label,15,white,'B')
 for j,(lab,upper) in enumerate(rows):
  y=399+49*j;box(36,y,523,46,lt,5);fit(47,y+30,lab,131,16,ink,'B')
  for k,(x,w) in enumerate([(181,89),(278,83),(369,79)]):
   field(x,y+5,w,36,f'r{j}v{k}',f'{code} row {j+1} '+['reference','device','error'][k],maxlen=9)
  fit(458,y+29,upper,95,15,teal,'B')
 if len(rows)<3:
  y=399+49*len(rows);box(36,y,523,46,pale,5);txt(48,y+30,'切换后多少秒稳定',16,ink,'B')
  field(212,y+5,76,36,'seconds',code+' settling time (s)',maxlen=7);txt(298,y+30,'秒',16,ink)
  fit(338,y+29,'从录像读实际秒数。',212,15,gray)
 note(554,hint)
 for i,(x,lbl) in enumerate([(36,'日期'),(187,'板号'),(339,'照片编号')]):
  txt(x,640,lbl,16,ink,'B');field(x+[45,45,80][i],616,[97,98,139][i],34,'id'+str(i),f'{code} '+['date YYYYMMDD','board id','photo id'][i],maxlen=[8,9,14][i])
 for i,(x,lbl) in enumerate([(37,'图像符合要求'),(222,'数值符合要求'),(407,'需要复测')]):
  field(x,674,23,23,f'flag{i}',f'{code} '+['display correct','values correct','retest'][i],True)
  txt(x+32,692,lbl,16,ink,'B')
 fit(37,731,'未测就留空。日期填八位数字，文件名用字母和数字。每次复测另存副本。',521,15,gray)
 foot()

rep_titles={41:'用电脑给主板供电，小帽放在哪一排？',104:'只用一根分线，同时给两处供电',201:'备赛时可选，出门前怎样核对器材？',202:'备赛时可选，怎样描述一个故障？'}
rep_intro={
 51:['操作终端是可以敲命令的文字窗口。看到 HEX validated，说明程序文件能读。','对照 firmware/images/SHA256SUMS 里的字符，完全一样才是同一份程序。'],
 53:['把程序写入主板叫烧录。用数据线把 CN1 接到电脑。电脑只连这一块板。','双击「写入主板.cmd」就能执行图里的命令，不需要再手动输入一次。'],
 104:['这就是第 45 页的分线。做过的只在断电时复查三端。还没有做的才从头制作。','主板 CN8 的第 7 孔只插一根针。给前端供电的 V0 头暂时单独包好。'],
 127:['主板的小 USB 口叫 CN1。发生器关输出，台式电源的夹线已撤，两根信号插头留在板外。','黑笔接公共零伏 CN10-3。接入前端板时这个孔给 G0 用，黑笔改夹同一根线的 G0 端。','CN10-1 的 VDDA 给测量电路供电。CN7-6 的 VREFP 是把数字换成伏数时用的参考电压。'],
 131:['中间这张图回顾刚才的检查。第 130 页已插好的线不用再拔。','主板还没通电，发生器没接。先按第 123 页把两个输入口的中心分别接到各自外圈。'],
 132:['用第 57 至 58 页的电脑窗口发 DUMP，主板会送来刚读到的两列数字。数字还没换成伏数，','叫原码，列名是 ch1_code 和 ch2_code。送信号前，先断开该口中心与外圈之间的短接线。','程序还没写入就先保存前端读数。移动接线前关闭发生器输出。'],
 138:['参考仪看实际输入，小屏看作品结果。先保持 HOLD 暂停状态。','做完第 2 步就去第 139 页把这批数字保存到电脑。保存后回这里做第 3 步。'],
 139:['从第 138 页来时，先别解除暂停。随包的 capture.py 能把板上的读数保存到电脑。','每次有 8192 对数字，每对是同时读到的两路输入。保存后回第 138 页第 3 步。'],
 201:['下面的对话只供备赛时选用。直接照第 205 页找器材和步骤也能完成。'],
 202:['平时练习也能直接查第 211 至 212 页。下面的对话只供备赛时选用。','正式测评的 15 分钟现场修改仅限登记队员操作，禁用 AI 和远程协助。']}
rep_steps={
 60:[(0,1,'能指出 JP2 同一排的 1、2 两针和第 52 页的三个实际电压。'),(1,1,'记录里有 JP2 同一排的 7、8 两针和两枚按钮的实测表现。'),(2,0,'捏住 CN1 上的 USB 插头外壳拔线。')],
 138:[(1,1,'照片上有 HOLD 和读数。先到第 139 页保存这批数据，再回到下面这一步。')]}
def replace_text(n,pg):
 def remove(r):pg.add_redact_annot(p.Rect(*r),fill=False)
 if n in rep_titles:
  remove((42,73,553,100))
  fit(42.5,96,rep_titles[n],511,22.2,ink,'B',19)
 if n in rep_intro:
  lines=rep_intro[n]
  remove((42,109,553,107+17*len(lines)))
  for i,s in enumerate(lines):fit(42.5,121+i*17.4,s,510,12.8,ink,'R',11.4)
 if n in rep_steps:
  old={60:['能指出 JP2 的 1、2 排和第 52 页的三个真实电压。','记录里有 JP2 的 7、8 排和两枚按钮的实测表现。','用手拔掉 CN1。'],138:['文件名带同一编号和“作品”，照片能读到数值。']}[n]
  for (a,b,new),before in zip(rep_steps[n],old):
   r,=pg.search_for(before)
   remove((r.x0,r.y0+2,r.x1,r.y1-2))
   fit(r.x0,r.y1-3.3,new,480,12.5 if not b else 11.5,ink if not b else tq,'R',10.9)
 if n in set(rep_titles)|set(rep_intro)|set(rep_steps):pg.apply_redactions(images=0,graphics=0)
def overlays():
 global page
 testref={v[1]:i+215 for i,v in enumerate(testlist)}
 testref.update({176:227,178:228,181:229})
 for n,pg in enumerate(orig,1):
  page=n;stream,=pg.get_contents();raw=pg.read_contents()
  assert raw.count(b'00030175000302690265026B> Tj')==1,n
  orig.update_stream(stream,raw.replace(b'00030175000302690265026B> Tj',b'0003017500030269026A0269> Tj'))
  replace_text(n,pg)
  if n in (1,2):
   y=650 if n==1 else 611
   box(42.5,y,510,116,pale,9)
   txt(57,y+30,'接着上次做，点这里找今天的步骤',18,teal,'B')
   btn(56,y+45,152,40,'手机导航  205',205,teal,white,15)
   btn(216,y+45,152,40,'周五分工  206',206,teal,white,15)
   btn(376,y+45,162,40,'十六组实测  213',213,teal,white,15)
   fit(57,y+106,'聊天预览不能跳页，就在阅读器里输入页码。电脑上要用的程序已放在这份 PDF 里。',478,12,gray,'R',11)
   if n==1:link(43,432,508,39,2)
  route=(207 if n<51 else 208 if n<61 else 209 if n<121 else 210 if n<137 else 212 if n<151 else 213 if n<184 else 231 if n<201 else 232)
  route=testref.get(n,route)
  title={207:'找接线图',208:'写入程序',209:'焊接与通电',210:'填六组电压',212:'核对读数',213:'看实测计划',231:'装盒与重测',232:'提交材料'}.get(route,'填写本组记录')
  if n==138:route=139;title='暂停时先保存'
  if n==139:route=138;title='回到第 3 步'
  if n==141:route=143;title='看八种设置'
  if n==201:route=205;title='直接找器材'
  if n==202:route=211;title='直接查故障'
  if n in (127,128,129,130):route=210;title='填六组电压'
  if n in (201,202):btn(42,676,510,49,'不需要对话也能做，点这里查'+('器材和步骤  205' if n==201 else '故障  211'),route,pale,teal,16)
  problem=211 if n<126 else 212
  for j,(x,w,title2,t) in enumerate([(42,102,'章节目录  2',2),(149,115,'手机导航  205',205),(269,124,'排查问题  '+str(problem),problem),(398,155,title+'  '+str(route),route)]):
   btn(x,776 if n!=141 else 778,w,25 if n!=141 else 23,title2,t,pale if j<3 else teal,teal if j<3 else white,12)
  for mat in re.finditer(r'第\s*(\d{1,3})\s*页',pg.get_text()):
   to=int(mat[1])
   if 1<=to<=204 and to!=n:
    for rect in pg.search_for(mat[0]):
     if 90<rect.y0<760 and not (n==1 and rect.y0>427):
      link(rect.x0-1,rect.y0,rect.width+2,rect.height,to)
  c.showPage()
def install_form(doc):
 for n,rc,key,desc,cb,lim in form:
  pg=doc[n-1];w=p.Widget()
  w.rect=p.Rect(rc);w.field_name=key;w.field_label=desc
  w.border_color=(.28,.51,.54);w.fill_color=(1,1,1);w.border_width=1
  w.text_color=(.01,.22,.24)
  if cb:w.field_type=p.PDF_WIDGET_TYPE_CHECKBOX
  else:
   w.field_type=p.PDF_WIDGET_TYPE_TEXT;w.text_font='Helv';w.text_fontsize=min(14,int((rc[2]-rc[0]-6)/lim*1.35));w.text_maxlen=lim
  added=pg.add_widget(w)
  if cb:
   # Draw the check mark as a path so offline viewers need no symbol font.
   xref=int(doc.xref_get_key(added.xref,'AP/N/Yes')[1].split()[0])
   doc.update_stream(xref,b'q 1 1 1 rg 0 0 23 23 re f 1 w .28 .51 .54 RG .5 .5 22 22 re S 0 .38 .34 RG 2.6 w 1 J 1 j 4 11 m 9 6 l 19 17 l S Q')
def build(target):
 global c
 assert len(orig)==204
 bf=io.BytesIO();c=Canvas(bf,pagesize=(W,H));c.setTitle('E-2-Scope')
 overlays();drawpages();c.save()
 assert not miss,miss
 ov=p.open(stream=bf.getvalue(),filetype='pdf')
 assert len(ov)==232
 orig.insert_pdf(ov,from_page=204,to_page=231,links=False)
 for i in range(204):orig[i].show_pdf_page(orig[i].rect,ov,i,overlay=True)
 toc=orig.get_toc()
 for t in toc:
  if t[0]==2 and t[2] in rep_titles:t[1]=rep_titles[t[2]]
 for n,title in titles:
  if n in [205,213,231]:toc.append([1,{205:'手机导航和现场分工',213:'四组基础和十二组提高实测表',231:'复测、装盒和提交'}[n],n])
  toc.append([2,title,n])
 orig.set_toc(toc,collapse=1)
 md=orig.metadata;md['title']='示波器整机操作手册 | E-2-Scope';md['subject']='接线、焊接、烧录、测量与十六组实测记录';orig.set_metadata(md)
 install_form(orig)
 for n,rc,t in sorted(set(links)):
  pg=orig[n-1]
  a={'kind':p.LINK_URI,'uri':t} if isinstance(t,str) else {'kind':p.LINK_GOTO,'page':t-1,'to':p.Point(0,0)}
  pg.insert_link({'from':p.Rect(rc),**a})
 orig.save(str(target),deflate=True,garbage=2)
 print('Wrote',len(orig),'pages',len(links),'new links',len(form),'form controls')
if __name__=='__main__':
 build(args.output_pdf)
