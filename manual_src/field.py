"""Single source of field tasks, old references, verified board nets & artwork."""
from pathlib import Path
import re, csv, json
M=Path(__file__).resolve().parent
ROOT=M.parent
PACK=ROOT/'整机操作包'
DRAW=ROOT/'hardware/drawings'
def read(path):return path.read_text('utf-8-sig')
def table(file):
    with (DRAW/(file+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def put(path,data):
    if not path.exists() or read(path)!=data:
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(data,encoding='utf-8',newline='\n')
roles={'A':'唐宽侖','B':'潘榕','C':'李中天'}
groups=[(1,'从实物找起点'),(5,'焊接与连接'),(37,'程序构建与烧录'),(51,'分开检查与整机联调'),(65,'校准与比赛测试'),(87,'装盒、复测与交付')]
nodes=[(1,'从实物开始'),(5,'主板和供电'),(7,'屏线与分叉'),(12,'屏幕与按钮'),(15,'输入板的元件'),(22,'板上的短线'),(32,'插座与开关'),(37,'认程序与构建'),(40,'检查与写入'),(43,'查看运行状态'),(49,'准备参考仪器'),(51,'单独给小板供电'),(55,'接入前的六组电压'),(60,'接通与查错'),(65,'八组校准'),(69,'阻抗和参考读数'),(71,'四组基础'),(76,'高频与小信号'),(78,'占空比和有效值'),(81,'频谱'),(83,'两路相位'),(85,'复查缺项'),(87,'装盒与复测'),(91,'记录与交付')]
checks={
6:'电脑供电看 STLK，板上选 3V3。移动跳帽时板上不能有电。',
12:'分线有三个端头。去小板的一支暂时绝缘，白插头仍在屏上。',
18:'三处地孔相通，正电源与地没有持续短路。芯片圆点与图同向。',
24:'U3 的两组中间电压没有焊在一起。G0 与 C0 的地端相通。',
30:'左右输入没有接到一起。两个通道各有一个入口和一根输出线。',
36:'插头有通道和孔号标签，信号头还没有接主板。',
42:'核对的是同一主板和同一份程序。第 41、42 页只需完成一种。',
48:'写入结果、屏幕启动和主板回复分别核实。输入板还未接信号。',
54:'台式电源两夹已撤走。输入板不能同时从两个地方取电。',
60:'六组实测都在允许范围内。断电接插头后核对两根信号和两根地线。',
66:'两个点属于同一通道、同一档和同一位数。用另一点检验。',
72:'用输入口实测值作比较。保留一次真实的切换和暂停结果。',
78:'H、S、D 各两行。两次占空比比较的是百分点。',
84:'相位取较小夹角。两组各有两路同屏照片和参考读数。',
90:'盒盖没有压线。合盖后不接电脑也能从关机状态进入测量。',
96:'核对报告、图纸、屏幕照片、程序版本与存档能否对上这一台。'}
links={1:8,2:5,8:11,9:10,11:12,14:37,36:48,38:40,41:43,42:43,45:48,46:48,47:43,48:51,63:65,64:65,67:68,73:81,81:74,80:82,96:2}
wires=[
('接好第三颗芯片的两组输入',[9,39,51,52,53,54],'前两根让 U3 的输出回到自己的输入。两组电阻的交点分别送给 U3 的 3 脚和 5 脚。'),
('接第二组中间电压和回线',[55,56,17,18,19,20],'前两根接 1.65 伏这一组，后四根是地线。地线和电阻的中点必须分开。'),
('把地和中间电压送到两侧',[21,22,23,8,10],'黑色回线到 G0。两根较长的线从 U3 的 1 脚去左右芯片的 3 脚。不要认成 7 脚。'),
('左边第一路，连接输入电阻',[1,2,3,4,5,6],'上排三个点相通。下面一排单独连通。W3 从芯片外侧绕到 5 脚，线身必须有绝缘层。'),
('第一路，接保护管和输出',[7,24,25,26,27],'先认三脚器件 D1 的单脚。芯片右边两排分别去 6 脚和 7 脚，中间不能连锡。'),
('右边第二路，连接输入电阻',[40,41,42,43,44,45],'这块芯片的圆点仍朝左上。R21 在芯片左边，不按镜像安装。'),
('第二路，接保护管和输出',[46,47,48,49,50],'第二路的输出通向 R25。接完后检查第二路 6 脚与 7 脚之间没有多余的锡。'),
('把两侧回线接到各自地孔',[11,12,13,14,15,16],'前三根到左侧地孔 G1，后三根到右侧 G2。G1、G2 已在背面经铜皮接到 G0。'),
('把电源送到左侧和中间',[28,29,30,31,32,33],'这组都接正电源。V0 是正电源入口，G0 才是地。电容两端之间不能用锡连起来。'),
('把电源送到右侧',[34,35,36,37,38],'这组也接正电源。最后在断电状态下用表确认 V0 与三颗芯片的 8 脚都通，与地没有持续短路。')]
def data():
    pins=table('pins');jump=table('jumpers');old=json.loads(read(M/'teaching.json'))
    atlas=json.loads(read(M/'atlas/catalogue.json'))
    pmap={p['器件']+'.'+p['引脚']:p for p in pins}
    assert len(pmap)==len(pins)
    jmap={int(j['线号']):j for j in jump}
    assert len(jmap)==len(jump)==56
    for j in jump:
        for k in 'AB':
            pin=pmap[j['端点'+k]]
            assert (pin['网络'],pin['顶面坐标或端子'])==(j['网络'],j['顶面坐标'+k]),(pin,j)
    cards=[]
    for part in re.split(r'(?m)^@',read(M/'field_cards.txt').strip())[1:]:
        head,gear,lead,*lines=part.strip().splitlines()
        name,art,team,ids,legacy=head.split('|')
        n,title=name.split(' ',1);n=int(n)
        c=dict(n=n,title=title,gear=gear,lead=lead,art=art,team=team,ids=ids.split(),old=list(map(int,legacy.split())),steps=[],code=[],wires=[])
        for l in lines:
            if l.startswith('!'):c['fix']=l[1:]
            elif l.startswith('?'):c['why']=l[1:]
            elif l.startswith('$'):c['code'].append(l[1:])
            elif l.strip():
                a,b=l.split('|',1);c['steps'].append([a,b])
        cards.append(c)
    for n,(title,nums,why) in enumerate(wires,22):
        steps=[]
        for i in nums:
            j=jmap[i];a,b=j['端点A'],j['端点B']
            pa,pb=[j['顶面坐标'+k] for k in 'AB']
            delta=sum(abs(int(x)-int(y)) for x,y in zip(pa[1:-1].split(','),pb[1:-1].split(',')))
            steps.append([f'接 W{i}，从 {a} {pa} 到 {b} {pb}',f'两端相通，'+('只连标出的相邻格。' if delta==1 else '跨过的铜格保持分开，线中段有绝缘皮。')])
        legacy=[i for i in range(79,103) if set(nums).intersection(int(x) for x in re.findall(r'W(\d+)',str(old[str(i)]['steps'])))]
        legacy+= {24:[84],26:[90],28:[96],31:[102]}.get(n,[])
        cards.append(dict(n=n,title=title,gear=f'断电的小板，短线最多 {len(nums)} 段、烙铁、焊锡、放大镜和万用表。已经接好的编号不补焊。',
          lead=('W 是线号。U3.1 指 U3 的第 1 脚。坐标从 G0 开始先数左右，再数上下。相邻格用短铜丝跨接，跨格用绝缘线。' if n==22 else '正面向上。数字是相对 G0 的格数，右和下为正。只接图中同一编号的两个点。')+why,
          art='wire'+str(n),team='AB',ids=['proto','wireB' if n<30 else 'wireR','iron','meter'],old=legacy,steps=steps,code=[],wires=nums,
          fix='金属丝碰到旁边的格子时先断开多余的连接。只有接错、断路或焊点松动时才返修。',why='每根完成后看两端和相邻格。确认有疑问的接点时用第 4 页的蜂鸣档。'))
    cards.sort(key=lambda c:c['n'])
    assert [c['n'] for c in cards]==list(range(1,97))
    assert sorted(x for c in cards for x in c['wires'])==list(range(1,57))
    for c in cards:
        n=c['n'];c['chapter']=max(i for i,(a,b) in enumerate(groups) if a<=n)
        c['next']=links.get(n,n+1)
        c['check']=checks.get(n,'')
        c['figure']=f'field_art/{n:02}.svg'
        if n==15:c['old']+=[32,33,35,36]
        assert 1<=len(c['steps'])<=6 and c.get('fix') and c.get('why'),c
        assert set(c['ids'])<={i['id'] for i in atlas},c['ids']
    index={i:[c['n'] for c in cards if i in c['old']] for i in range(1,205)}
    assert all(index.values())
    # Old phone navigation and records were pages 205–232, outside the action book.
    extra={205:[2,1],206:[1,2,48],207:[8,11,12,13],208:[38,40,41,42,43],
           209:[15,22,51],210:[59,60],211:[47,43],212:[64,63],213:[85],214:[70,71],
           231:[64,90,93],232:[94,95]}
    extra.update({i:[n,91 if i<219 else 92] for i,n in enumerate(
        [72,73,74,75,76,76,77,77,78,78,79,80,81,82,83,84],215)})
    index.update(extra)
    assert set(index)==set(range(1,233))
    last=['按实物找入口','按实物和分工继续','屏线已有试接','程序与写入','输入板与供电','六组电压','写入或黑屏','示波器读数异常','十六组记录','比较两个屏幕']
    last += [name+' 的原始记录' for name in 'B1 B2 B3 B4 H1 H2 S1 S2 D1 D2 R1 R2 F1 F2 P1 P2'.split()]
    last += ['真实故障的复测','交付材料核对']
    return dict(cards=cards,groups=groups,nodes=nodes,roles=roles,old=index,pins=pins,jumpers=jump,legacy=[old[str(i)]['title'] for i in range(1,205)]+last)
def generate():
    from field_art import figure
    d=data()
    for c in d['cards']:put(M/c['figure'],figure(c,d))
    tablelines=['# 原手册与现行图号对照','','原来第 1–204 页为操作，205–232 页为导航和记录。下表用于查资料。原来第 32、33、35、36 页的纯练习已经退出制作流程。对应链接只用于找正式焊点。','','|旧页|原来要找什么|当前图号|','|---|---|---|']
    for n,targets in d['old'].items():
        title=d['legacy'][n-1].replace('|','／')
        if n in (32,33,35,36):title='原练习已取消，直接看正式板'
        if n==231:title='只在出错或装配变化时复测'
        if n==206:title='按已有结果找分工'
        tablelines.append(f'|{n}|{title}|'+ ' · '.join(f'[{i}](../docs/PROJECT_GUIDE.html#p{i})' for i in targets)+'|')
    put(M/'PAGE_MAP.md','\n'.join(tablelines)+'\n')
    put(M/'field.js','window.E2FIELD='+json.dumps(d,ensure_ascii=False,indent=1)+';\n')
    print(f"Checked {len(d['cards'])} pages, {len(d['pins'])} pins, {len(d['jumpers'])} wires and {len(d['old'])} previous pages")
    return d
if __name__=='__main__':generate()
