"""Figures in board-top coordinates. No live measurement is substituted by artwork."""
import re,math
from field import M,read
from bench.graphics import svg,line,rect,txt,jack,make,navy,blue,green,orange,muted
bg='#f0f6f8'; ice='#e6f4ee';red='#b64222';warm='#fff0df';black='#142f3d';grey='#d0dee2';white='#fff'
def dot(x,y,r,c=blue,b='none',sw=2):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{b}" stroke-width="{sw}"/>'
def mid(x,y,t,n=18,color=navy,bold=False):return txt(x,y,t,n,color,'middle',bold)
def pin(x,y,male=True,flip=False):
    s=rect(x-24,y-12,48,24,black,r=4)+rect(x-19,y-8,18,6,'#567082',r=1)
    a=-1 if flip else 1
    return s+(line(x+a*24,y,x+a*51,y,'#89969b',6)+line(x+a*24,y-2,x+a*50,y-2,'#dee0e0',2) if male else dot(x+a*16,y,5,'#020a0f','#cbd7da',2))
def header(s,foot):
    return txt(22,35,s,21,navy,bold=True)+txt(23,333,foot,16,muted)
def grid(title,cols,rows,widths,foot='',x=14,head=50,bottom=302):
    xs=[x+sum(widths[:i]) for i in range(len(widths))]
    s=header(title,foot);height=(bottom-head)/(len(rows)+1)
    for i,row in enumerate([cols]+rows):
        y=head+i*height;fill=navy if i==0 else (bg if i%2 else ice)
        s+=rect(x,y,sum(widths),height-2,fill,r=3)
        for j,text in enumerate(row):
            w=widths[j];n=min(18,0.68*height, (w-8)/max(1,sum(0.59 if ord(a)<255 else 1 for a in str(text))))
            s+=mid(xs[j]+w/2,y+height/2+n*.31,text,n,white if i==0 else (navy if j else blue),not j)
    return svg(s)
def sketch(title,rows,foot=''):
    return grid(title,['看这里','对应的文件或动作','正确状态'],rows,[133,270,219],foot)
def analog(c,d):
    ids=c['art'].split(':')[1].split(',')
    boxes={17:[ids[:3],ids[3:]],18:[ids[:2],ids[2:]],19:[ids],20:[ids],21:[['D1','D2'],ids[2:6],ids[6:]]}[c['n']]
    s=header('输入小板正面   /   数字从 G0 开始','右为正，向下为正。深色圆点标出第 1 脚。空格之间不连锡。')
    for ix,box in enumerate(boxes):
        x0=14+624*ix/len(boxes);w=624/len(boxes)
        pins=[(p['器件'],p['引脚'],*map(int,p['顶面坐标或端子'][1:-1].split(','))) for p in d['pins'] if p['器件'] in box]
        if c['n']==21 and not ix:
            s+=rect(x0,46,w-7,253,bg)
            for k in range(2):
                a=x0+98;y=106+k*124
                s+=mid(a,y-37,'D'+str(k+1)+'   ·   单脚向上',16,blue,True)+rect(a-27,y-18,54,48,navy)+dot(a,y-20,7,blue)
                for _,i,x,v in [p for p in pins if p[0]=='D'+str(k+1)]:
                    m=a+(0 if i=='3' else -50 if i=='1' else 50);n=y+24 if i!='3' else y-18
                    s+=dot(m,n,8,orange if i=='1' else blue)+mid(m,n+24 if i!='3' else y+7,f'{x},{v}',13,navy if i!='3' else white,True)
            continue
        xx=[p[2] for p in pins];yy=[p[3] for p in pins]
        xmin,xmax=min(xx),max(xx);ymin,ymax=min(yy),max(yy)
        cell=min(51,(w-59)/(xmax-xmin+1),213/(ymax-ymin+1))
        left=x0+(w+12-cell*(xmax-xmin))/2;top=177-cell*(ymax-ymin)/2
        s+=rect(x0,46,w-6,255,bg)
        for x in range(xmin,xmax+1):
            X=left+cell*(x-xmin)
            s+=mid(X,top-cell*.5-5,x,16,blue,True)
            for y in range(ymin,ymax+1):
                Y=top+cell*(y-ymin)
                if x==xmin:s+=txt(left-cell*.5-5,Y+5,y,15,muted,'end')
                s+=rect(X-cell*.47,Y-cell*.47,cell*.94,cell*.94,'#eadcca',r=2)
        for name in box:
            pts=[(i,left+(a-xmin)*cell,top+(b-ymin)*cell) for k,i,a,b in pins if k==name]
            X=[p[1] for p in pts];Y=[p[2] for p in pts];a,b=min(X),min(Y);endx,endy=max(X),max(Y)
            color=green if name[0]=='C' else (black if name[0]=='U' else (red if name=='V0' else blue))
            s+=rect(a-cell*.41,b-cell*.4,endx-a+cell*.82,endy-b+cell*.80,color,r=3)
            s+=mid((a+endx)/2,(b+endy)/2+5,name,min(cell*(.34 if a==endx else .52),19),white,True)
            for i,x,y in pts:
                if i=='1' or len(pts)>2:s+=dot(x-cell*.28,y-cell*.25,cell*.115,'#ffc070' if i=='1' else '#cddade')
                if len(pts)>2:s+=mid(x,y+6,i,16,white,True)
    return svg(s)
def wires(c,d):
    s=header('每一行只接两端，中间经过的格子不焊','铜格正面   /   括号里先看左右，再看上下。条线长度不代表用线长度。')
    for i,key in enumerate(c['wires']):
        w=d['jumpers'][key-1];y=68+i*43
        s+=rect(13,y-21,624,40,bg if i%2==0 else ice,r=6)+txt(23,y+7,'W'+str(key),17,navy,bold=True)
        s+=txt(77,y+7,w['端点A']+'  '+w['顶面坐标A'],17,navy)+line(248,y,417,y,red if w['网络']=='3V3' else blue,4)+dot(248,y,7,navy)+dot(417,y,7,navy)
        s+=txt(435,y+7,w['端点B']+'  '+w['顶面坐标B'],17,navy)
    return svg(s)
def screen(second):
    groups=[('CN7',10,{16:'5 · CS',18:'6 · DC',20:'7 · RST'}),('CN10',5,{2:'8 · BL'})] if second else [('CN8',6,{7:'1 · VCC 分叉',11:'2 · GND'}),('CN7',8,{13:'3 · DIN',10:'4 · CLK'})]
    s=header('主板正面    /    CN1 小口向上','从每排自己的第一行起数。每行左边单号，右边双号。加粗的圆点才接线。')
    for j,(name,rows,marks) in enumerate(groups):
        x=164+j*318
        s+=rect(x-153,47,305,258,bg)+mid(x,69,{'CN7':'右上','CN8':'左上','CN10':'右下'}[name]+'   '+name,17,blue,True)
        s+=rect(x-29,80,58,rows*21+8,black)
        for i in range(1,rows*2+1):
            side=1 if i%2==0 else -1;X=x+side*13;y=94+((i-1)//2)*21
            col=(red if i==7 else '#00736a') if i in marks else grey
            s+=dot(X,y,9,col)+mid(X,y+4.5,i,12,white if i in marks else black,True)
            if i in marks:
                s+=line(X+9*side,y,X+22*side,y,col,2)
                s+=txt(X+side*25,y+6,marks[i],16,col,'start' if side>0 else 'end',True)
    return svg(s)
def custom(key,c):
    if key=='cover':
        s=rect(16,18,618,311,navy,r=17)+rect(41,60,361,213,black,'#567286',10)
        for i in range(1,9):s+=line(42+40*i,62,42+40*i,272,'#365568',1)
        for i in range(1,6):s+=line(42,62+i*35,402,62+i*35,'#365568',1)
        for off,col in [(0,'#84eedc'),(.8,'#ffbd71')]:
            s+='<polyline points="'+' '.join(f'{48+i*2},{164-69*math.sin(.104*i+off):.1f}' for i in range(175))+f'" fill="none" stroke="{col}" stroke-width="4"/>'
        return svg(s+txt(431,104,'E² / SCOPE',29,white,bold=True)+txt(431,150,'双通道示波器',23,white,bold=True)+txt(431,182,'装配与测试手册',20,'#b3dcde')+dot(467,241,19,red,'#fff')+dot(553,241,19,'#061a21','#fff')+mid(468,287,'HOLD',15,white)+mid(553,287,'VIEW',15,white)+txt(46,303,'示意图    /    实测请看作品小屏',16,'#c3e0eb'))
    if key=='heads':
        s=header('只看屏线远离白插头的一端','如果是散铜丝，暂时停在这里。J2 白色原配插头始终保留。')
        for i in range(2):
            x=17+i*316;s+=rect(x,55,300,232,ice if not i else bg)+mid(x+150,91,['看见突出的金属针','壳里有孔'][i],21,navy,True)
            s+=line(x+8,154,x+290,154,red,8)+rect(x+70,117,168,76,ice if not i else bg)
            s+=pin(x+87,154,i==0)+pin(x+211,154,i==1,True)+mid(x+84,206,'屏线'+['公头','母头'][i],16,muted)+mid(x+215,206,'支路'+['母头','公头'][i],16,green,True)
            s+=mid(x+150,258,['分线留下母头','分线留下公头'][i],20,green,True)
        return svg(s)
    if key=='split':
        if c['n']==9:
            s=header('先看屏线端头   /   数字表示取第几根红色备用线','前三段焊成一个分叉。最右的 V0 短线单放，图中没有画任何剪断长度。')
            for i,label in enumerate(['主板 CN8-7','接屏幕','去小板','单放给 V0']):
                s+=mid(198+i*123,75,label,17,blue,True)
            for r,row in enumerate([[(1,1),(1,0),(2,0),(2,1)],[(1,1),(2,1),(1,0),(3,1)]]):
                y=134+r*113
                s+=rect(12,y-42,492,104,[bg,ice][r])+rect(507,y-42,120,104,warm)
                s+=mid(71,y+3,['屏线有针','屏线带孔'][r],18,navy,True)+mid(71,y+34,['用两根','缺针用三根'][r],15,muted)
                for i,(k,m) in enumerate(row):
                    x=198+i*123
                    s+=line(x-45,y-4,x-5,y-4,red,7)+pin(x-6,y-4,m)+mid(x,y+36,str(k)+' 号 · '+('针' if m else '孔'),17,green,True)
            return svg(s)
        s=header('通断检查   /   两种屏线共用同一个分叉','只看上面一支的配对。若屏线带孔，该支换成公针。V0 那一段随输入板。')
        s+=line(75,168,246,168,red,9)+pin(76,168,True,True)+txt(30,131,'入口 · 公针',18,navy, bold=True)+txt(30,208,'去 CN8-7',17,muted)
        for y,lab,sub in [(92,'屏线有针时留孔','原配屏线 VCC'),(249,'去小板 · 留孔','公针短线去 V0')]:
            s+=line(230,168,320,y,red,9)+line(320,y,393,y,red,9)+pin(386,y,False)+line(496,y,605,y,red,9)+pin(487,y,True,True)+mid(350,y-24 if y<200 else y+34,lab,16,navy,True)+mid(535,y+39,sub,17,blue,True)
        return svg(s+rect(177,152,84,32,navy)+mid(216,229,'一处焊点',16,muted)+dot(604,249,9,orange))
    if key=='splice':
        s=header('三段参与分叉，第四段去小板','黑色为热缩管，橙色为铜芯。冷却后看两条支路之间有没有露铜。')
        for i,title in enumerate(['先穿管','三端相接','包严焊点']):
            y=85+89*i;s+=txt(24,y+7,title,19,navy,bold=True)+line(145,y,345,y,red,9)+line(350,y,435,y-25,orange,7)+line(350,y,435,y+25,orange,7)
            for a in [-1,1]:s+=line(397,y+a*14,435,y+a*25,red,10)+line(435,y+a*25,595,y+a*25,red,10)
            s+=line(305,y,348,y,orange,7)+rect(157 if i!=2 else 284,y-15 if i!=2 else y-24,114 if i!=2 else 123,30 if i!=2 else 48,black)
            if i==0:s+=rect(323,y-19,17,36,white,r=0)
            if i==1:s+=rect(314,y-11,67,22,'#879aa5')
        return svg(s)
    if key in ('screen1','screen2'):return screen(key=='screen2')
    if key=='buttons':
        s=header('按钮背面    /    每只两个焊片','两只按钮共用 CN10-5，只要一根进主板的地线。黑线的分叉方法见第 10 页。')
        for i,y in enumerate([108,242]):
            s+=line(92,y,272,y,red if not i else black,6)+dot(308,y,52,red if not i else black)+jack(280,y)+jack(333,y)+line(344,y,413,y,navy,6)+line(413,y,452,175,navy,6)
            s+=txt(24,y-22,['红钮 · HOLD','黑钮 · VIEW'][i],18,navy,bold=True)+txt(24,y+34,'CN10-'+str(8+2*i),18,navy)
        return svg(s+line(452,175,592,175,navy,6)+pin(570,175)+txt(479,137,'地 CN10-5',18))
    if key=='meter':
        s=header('表笔插孔相同，切换的是旋钮位置','红线不能插标 A 或 mA 的电流孔。带电时只量电压。')
        for i,x in enumerate([22,337]):
            s+=rect(x,52,292,247,bg)+mid(x+146,82,['查通断 · 断电','看电压 · DC V'][i],20,blue,True)+rect(x+67,93,158,39,black)+mid(x+146,120,[')))','V   DC'][i],19,white,True)
            s+=dot(x+146,180,36,white,grey)+line(x+146,180,x+122+48*i,157,blue,7)
            for j,k in enumerate(['A','COM','VΩ']):
                a=x+78+j*70;s+=mid(a,242,k,16,navy)+dot(a,262,11,[grey,black,red][j])
                if j:s+=line(a,262,a+(-18 if j==1 else 18),297,[grey,black,red][j],5)
        return svg(s)
    if key=='tails':
        s=header('两只独立插头   /   47 pF 靠近主板','A 是信号铜条，B 是回线铜条。每只电容跨在两条分开的铜条之间。')
        for i,x in enumerate([11,331]):
            s+=rect(x,49,306,248,bg)+mid(x+153,81,'通道 '+str(i+1),19,navy,True)
            for j,tag in enumerate([['R15.2','G1'],['R25.2','G2']][i]):
                y=149+j*70;s+=line(x+71,y,x+212,y,blue if not j else navy,6)+rect(x+94,y-12,82,24,'#d89846')+txt(x+14,y+6,tag,16,navy, bold=True)
                s+=txt(x+194,y+6,[['CN7-12','CN7-8'],['CN9-7','CN8-13']][i][j],17,navy,bold=True)
            s+=rect(x+125,147,24,73,green)+mid(x+136,125,'A',15,blue,True)+mid(x+136,251,'B',15,blue,True)+mid(x+146,281,['PA6  /  C12','PB1  /  C22'][i],16,muted)
        return svg(s)
    if key=='teeOut':
        s=header('测插头时，主板的信号孔仍空着','参考仪 C1 看作品入口，C2 看同一路插头。两只地夹只能碰公共地。')
        for x,y,a,b in [(12,79,'发生器','同轴线'),(210,79,'作品入口','T 接头'),(424,79,'输入小板','采样线头'),(211,223,'参考 C1','看入口'),(424,223,'参考 C2','看线头')]:
            s+=rect(x,y,170,75,bg,blue)+mid(x+85,y+28,a,18,navy,True)+mid(x+85,y+55,b,16,muted)
        return svg(s+line(182,114,210,114)+line(380,114,424,114)+line(296,155,296,222,blue)+line(509,155,509,222,red)+txt(135,194,'中心',16,blue)+txt(534,194,'信号',16,red))
    if key=='impedance':
        s=header('串入已量过的电阻    /    先关输出再改线','两支探头的输入电阻可能不同。计算时用接在 Vx 那一支的实际值 Ri。')
        s+=rect(12,126,123,92,bg,blue)+mid(74,178,'信号源',21,navy,True)+rect(492,126,143,92,bg,blue)+mid(563,178,'作品输入',20,navy,True)
        return svg(s+line(135,149,492,149)+rect(268,134,99,30,orange)+mid(317,156,'Rs',19,white,True)+line(135,204,492,204)+dot(202,149,7,blue)+dot(433,149,7,blue)+line(202,96,202,149,blue)+line(433,96,433,149,blue)+mid(202,83,'前端 Vs',19,blue,True)+mid(433,83,'后端 Vx',19,blue,True)+mid(325,247,'外壳共地，地线不串电阻',18,muted))
    if key in ['H','S','D']:
        s=header({'H':'每个频率分别读数   /   1.00 Vpp','S':'小信号档   /   只给毫伏级输入','D':'每一轮的高电平占比'}[key],'示意图，横轴按每一组的周期分别缩放。读数以参考仪为准。')
        labels={'H':['200 kHz','500 kHz'],'S':['1 kHz · 50 mVpp','10 kHz · 100 mVpp'],'D':['20%','75%']}[key]
        for j in range(2):
            x=14+316*j;s+=rect(x,58,301,236,bg)
            for t in range(1,4):s+=line(x+14,82+t*40,x+287,82+t*40,grey,1)
            for t in range(3):s+=line(x+16+134*t,82,x+16+134*t,242,muted,1,'4 5')
            coords=[]
            for i in range(269):
                phase=i/134
                v=(1 if phase%1<[.2,.75][j] else -1) if key=='D' else math.sin(2*math.pi*phase)
                coords.append(f'{x+16+i},{162-v*60:.2f}')
            s+='<polyline points="'+' '.join(coords)+f'" fill="none" stroke="{blue}" stroke-width="3"/>'
            s+=mid(x+150,275,key+str(j+1)+'   '+labels[j],17,navy,True)
        return svg(s)
    if key in ['gui','flash','build','info','generator','capture','meterWave']:
        title,rows,foot={
        'gui':('STM32CubeProgrammer   /   界面位置示意',[('右侧 · ST-LINK','Serial number     /     Connect'),('左侧 · 写入页','Erasing & Programming'),('文件路径','File path             …  选择 HEX'),('写入后校验','Verify programming  已勾选'),('底部日志','Download verified successfully')],'先确认文件和主板。不要点整片擦除。'),
        'flash':('写入主板.cmd   /   提示顺序示意',[('选来源','1 参考     2 本次编译     3 团队定稿'),('选文件','HEX 路径   +   SHA-256'),('看连接','下载器序号   +   芯片 UID'),('内容相同','结束，不再重复写入'),('内容不同','核对后按窗口要求确认，否则取消')],'没有检测到唯一目标板时，先不要写。'),
        'build':('从当前目录的源码开始',[('切换位置','cd firmware'),('开始编译','python build.py'),('查看输出','build/E2Scope.hex'),('核对文件','python verify_image.py build/E2Scope.hex'),('看本次记录','build/build.json     ·     verified')],'失败后不能把上次留下的文件当作这次生成的文件。'),
        'info':('串口窗口   /   关键字的位置示意',[('INFO','UID     MODE     BITS     FLAGS'),('CALSEE','CAL  通道  档位  位数  …'),('估计值','NOMINAL'),('已设置','MEASURED'),('共八行','END')],'这些文字是识别提示。保存时要保留完整原文。'),
        'generator':('SDG1062X   /   设置区示意',[('Waveforms','Sine 正弦   Square 方波   Ramp 斜坡'),('Frequency','Hz / kHz   频率'),('Amplitude','Vpp / mVpp   最高到最低的电压差'),('Offset','V   整体上下移动多少'),('Output','改线时保持 OFF，确认负载后再开')],'负载设为高阻。用参考仪在作品输入口复核，不能只抄面板。'),
        'capture':('一帧数据怎样保存',[('红钮','HOLD    锁住当前画面'),('电脑读取','DUMP    读取同一批数字'),('开头','fs · 位数 · 两路档位 · 换算系数'),('中间','每一行各有第一路和第二路的数字'),('结尾','END   完整后再分析')],'同一串口只能由一个窗口占用。先保留原文再比较。'),
        'meterWave':('参考示波器   /   测量菜单示意',[('CH1','DC 直流耦合    1 MΩ 高阻'),('Measure','Source   C1    测量来源'),('Frequency','频率      Hz'),('Peak-Peak','峰峰值   Vpp'),('Min / Max','最低电压和最高电压，保留正负号')],'参考仪的端接与探头倍率必须同实际接法相符。')
        }[key]
        s=header(title,foot)+rect(17,53,616,244,black)
        for i,(tag,msg) in enumerate(rows):
            s+=txt(34,88+i*44,tag,17,'#81e9cf',bold=True)+txt(193,88+i*44,msg,17,white)
            if i<4:s+=line(36,104+i*44,614,104+i*44,'#355361',1)
        return svg(s)
def figure(c,d):
    k=c['art']
    if k.startswith('parts:'):return analog(c,d)
    if k.startswith('wire'):return wires(c,d)
    if re.fullmatch(r'[aD]\d\d',k):
        return read(M/('analog' if k[0]=='a' else 'digital')/(k+'.svg')).replace('；','。').replace('冷启动现场读屏','断电重启看画面')
    special=custom(k,c)
    if special:return special
    if k in ['tee']:return make(('wire',k))
    if k in ['F1','F2']:return make(('peaks','1 kHz','3 kHz','1/3' if k=='F1' else '1/2'))
    waves={
        'B1':('sine','200 Hz   /   1.00 Vpp',1),'B2':('sq','1 kHz   /   2.00 Vpp   /   50%',2),'B3':('tri','10 kHz   /   4.00 Vpp',4),'B4':('sine','50 kHz   /   0.50 Vpp',.5),
        'R1':('up','1 kHz   /   2.00 Vpp   /   平均 +1.00 V',2),'R2':('down','1 kHz   /   2.00 Vpp   /   平均 −0.50 V',2),
        'P1':('phase','1 kHz   /   两路各 2.00 Vpp   /   角度仅作示例',2),'P2':('phase','10 kHz   /   两路各 2.00 Vpp   /   角度仅作示例',2),
    }
    if k in waves:return make(('wave',*waves[k],'V',45 if k=='P1' else 120,.5)).replace('本页记录栏','第 91 或 92 页')
    tables={
    'route':('从哪一页开始',['手里的实物','要接着做什么','页码'],[['主板和屏','接线、按钮、输入板','05–36'],['电脑和主板','构建、写入、看运行','37–50'],['两块板','先分别测，再接到一起','51–64'],['会出波形的机器','校准和十六组检查','65–86'],['外壳与成品','装盒、复测和交付','87–96']],[183,272,167],'点击下方对应的一行跳转。'),
    'switch':('每只开关分别认两列',['焊片标签','第一路','第二路'],[['A 中','R14.2','R24.2'],['A 小','U3.7','U3.7'],['B 中','CN10-4','CN10-6'],['B 小','G1','G2'],['A 宽、B 宽','两片各自绝缘','两片各自绝缘']],[170,226,226],'中是公共脚，小是小档导通的脚。按第 33 页实测位置，不按拨杆方向猜。'),
    'calgrid':('同一块主板的八行',['通道与拨钮','NORMAL · 12 位','FAST · 10 位'],[['第一路 · 宽','1    0    12','1    0    10'],['第一路 · 小','1    1    12','1    1    10'],['第二路 · 宽','2    0    12','2    0    10'],['第二路 · 小','2    1    12','2    1    10']],[181,219,222],'数字顺序是通道、档位、位数。每行使用同一接法下的三个电压。'),
    'gate':('接主板信号孔之前    /    每格都看最低、最高电压',['输入和档位','一路 Min / Max (V)','二路 Min / Max (V)'],[['宽 1 kHz 5 Vpp','',''],['小 1 kHz 50 mVpp','',''],['小 10 kHz 100 mVpp','','']],[226,198,198],'必须有 6 组各自的真实极值。任何一格越界、缺读数或削平都先不接。'),
    'baseform':('四组基础    /    频率用 Hz，峰峰值用 V',['组','参考频率 / 幅度','作品频率 / 幅度','清晰 / 识别 / 秒'],[[f'B{i}','','',''] for i in range(1,5)],[51,190,190,191],'下方空栏可在支持填写的阅读器中输入。照片和详细读数另存。'),
    'highform':('提高四类    /    两边读数使用同一单位',['组','参考仪原值','本机原值','误差和现象'],[[k+str(i),'','',''] for k in 'HSDRFP' for i in [1,2]],[64,182,182,194],'频谱填两峰和比值。相位填角度及同屏结果。',14,47,308),
    'matrix':('按四组基础和四类提高逐项查看',['项目','编号','看哪些结果'],[['基础','B1 · B2 · B3 · B4','稳定、识别、频率、幅度'],['高频与小信号','H1 · H2 · S1 · S2','稳定、频率、幅度'],['占空比与有效值','D1 · D2 · R1 · R2','正占空比、直流、总有效值'],['频谱','F1 · F2','频谱、两峰、幅度比'],['相位','P1 · P2','同屏、较小夹角']],[154,191,277],'基础还要核对自动量程、暂停和输入改变后的刷新。提高四类分别记录。')
    }
    if k in tables:return grid(*tables[k])
    steps={
    'tree':('找到解压出来的整机操作包',[['打开终端','打开操作终端.cmd','窗口位于这一份包里'],['核对或写入','写入主板.cmd','出现来源选择'],['源码','firmware / main.c','板上程序的入口'],['工具','software / scope_ref.py','电脑上的计算方法'],['接线图','hardware / drawings','可查每一根线']],'双击压缩包只能浏览。先解压，确认能看到同层的子文件夹。'),
    'versions':('先选来源，再对文件指纹',[['参考','images/e2scope.hex','随操作包提供'],['重新编译','build/E2Scope.hex','本次生成并校验成功'],['个人副本','另一目录的 build','不能混入团队版本'],['团队定稿','release 目录及清单','需要实际核定记录']],'图中的路径从各自的 firmware 目录开始。没有定稿清单就没有定稿。'),
    'code':('沿真实源码读一次',[['main.c','接收这一批数字','读出两路与档位'],['sampling.c','选择下一批采集设置','时间间隔合适'],['dsp.c','还原电压和测量','找到重复的形状'],['lcd.c','把结果画到屏上','显示图形和数字'],['cal.c','提供每路的换算','使用对应的一行']],'完整文件在 firmware 下。板上结果和电脑复算按第 63 页比较。'),
    'diagnose':('看最后一条成功的消息',[['找不到主板','查 CN1、数据线和跳帽','电脑能列出下载器'],['版本不明','回到第 38 页','核对文件指纹'],['写后不一致','停止继续执行','检查供电和连接'],['板子有灯','第 43 页看白头和背光','以实际启动为准']],'同一文件通过校验，就不为修接线再次写入。'),
    'handoff':('按手中已有的结果选去向',[['主板','屏幕已启动、版本可查','等小板单独检查'],['小板','元件、短线、开关已查','第 51 页单独供电'],['两块都好','撤台式电源后共用供电','第 55 页查上限'],['信号插头','六格都满足条件','第 60 页断电接入']],'两条制作路线可同时进行。未验证的信号线不接采样孔。'),
    'wide':('宽档    /    输出关闭时先选档',[['输入','正弦 1 kHz，零偏移','从低幅度开始'],['参考仪 C1','看入口真实峰峰值','逐渐到 5.00 Vpp'],['参考仪 C2','看采样插头','保留 Min、Max'],['第二路','换到另一个输入与插头','另一组真实结果']],'最高点和最低点不能变平。测量范围以本机实测供电和参考电压为准。'),
    'small':('小档只用这两种小信号',[['先关输出','调小幅度再动拨钮','面板单位是 mV'],['第一组','1 kHz   /   50 mVpp','两路各记一对数'],['第二组','10 kHz   /   100 mVpp','两路各记一对数'],['测完','关闭输出','恢复宽档']],'大信号绝不能留在小档。每一个插头的波形都要单独看。'),
    'compare':('看同一批数字从哪里开始不一样',[['第一处','原始文件和开头说明','行数、通道、单位对上'],['第二处','数字换回入口电压','位数、档位和系数对上'],['第三处','在同一批数据上找周期','触发和频率有依据'],['第四处','板上结果、电脑复算','差异能找到原因']],'参考仪看真实输入。电脑计算只能检查保存下来的这批数据。'),
    'fault':('先看第一个出现异常的位置',[['输入不对','看发生器和 T 头','先让参考仪读对'],['插头不对','查本路拨钮、供电和焊点','越界先断开'],['原始数字不变','查 PA6、PB1 与档位','确认采集有更新'],['计算不对','核对系数和同帧读数','看第 63、65 页'],['屏幕不对','核对背光和 8 个信号','不盲目重写']],'修后只复测受影响的地方。改变供电或增益时，先重新检查电压范围。'),
    'calpoints':('一行换算只用 A、B 两点建立',[['A 点','表测电压 VA','同一通道平均数字 a'],['B 点','表测电压 VB','同一通道平均数字 b'],['每格多少伏','(VB − VA) ÷ (b − a)','本机应为负数'],['独立检查','再取第三个点','不放回 A、B 计算']],'a 与 b 不能相同。两点都要离开截顶的区段。'),
    'calcmd':('先在内存中试用一行',[['软件计算','calibrate.py','输出一行 CAL'],['对应关系','通道、档位、位数','三项要完全相同'],['串口发送','CAL 加实测系数','OK RAM USE SAVE'],['读回','CALSEE','只核对新改的那行']],'窗口中的示例数字不能当成本机结果发送。'),
    'third':('用第三点查换算，保存后再读回',[['第三点','量入口电压与换算值','保留偏差'],['保存','SAVE','OK SAVED'],['断电重启','同一 UID 的 CALSEE','系数与标记仍在'],['恢复自动','AUTO','OK AUTO']],'几行一起验证好可以合并保存。确认读取的是同一台机器。'),
    'basic':('四组使用同一组判断方法',[['波形','2 至 5 个完整周期','稳定不滚动'],['名称','SINE / SQUARE / TRIANGLE','自动识别正确'],['频率','误差 ≤ 2%','到 5% 以内半分'],['峰峰值','误差 ≤ 5%','到 10% 以内半分'],['切换','输入变化后 ≤ 2 秒','另看自动量程与暂停']],'每题保留原值。一个结果不理想仍继续核对其他项目。'),
    'range':('补上固定测试没有覆盖的地方',[['零输入','无外部源，入口短到地','记录波动'],['低端','100 Hz，宽档','能稳定显示'],['大幅度','至 5.00 Vpp，宽档','线头安全且不削平'],['边界','用已有结果比对范围','补缺少的组合']],'改变接法要按第 3 页断电。接回发生器前先去掉短接。'),
    'record':('保留一次测量的来龙去脉',[['机器','板号、接线、程序指纹','能知道是哪台'],['输入','信号、偏移、档位、端接','能在台上还原'],['读数','参考值、本机值和单位','能重新算出误差'],['附件','屏幕、接线、采样文件','换台电脑也能查'],['修复','原因与受影响的项目','新旧值都留下']],'表格在 test_data/records.csv。原始数据不要只剩一张汇总图。'),
    'deliver':('交付前核对同一台作品',[['主机','盒盖、标签、两路输入','无电脑也能测量'],['程序','提交号、HEX 与校准记录','对应实测版本'],['设计报告','按官方模板写实测和分工','图纸、误差可查'],['个人材料','实际承担的工作和原始记录','各自能解释'],['提交','预约与文件以组委会为准','保存实际提交结果']],'公开材料不含电脑账户路径、设备序号或个人练习存档。'),
    'final':('在测评台上只用真实作品',[['供电','低压直流，输入共地','不靠电脑显示'],['开测前','按规则自检','检查主屏和档位'],['正在测量','调档或使用自动量程','不人工输入答案'],['切换项目','看本机读数与状态','保留实际结果'],['现场修改','按现场要求进行','保存改动和验证结果']],'改线先关输出。设备有异常先停下，按第 64 页排查。'),
    'atlas':('在解压后的文件夹中查找',[['零件','立体图鉴 / index.html','拖动模型看正反面'],['电路和焊点','hardware / drawings','顶面坐标和 56 根线'],['程序','firmware 和 software','C 源码及电脑工具'],['官方原件','reference / official','题目、章程、模板'],['实测','test_data / records.csv','另存本机实测副本']],'手册里的三维图需要兼容阅读器。手机可以直接看对应的静态图。')
    }
    return sketch(*steps[k])
