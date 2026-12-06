"""Lay out the single-volume, offline, printable field manual."""
from pathlib import Path
import base64,json,os,sys,re
from html import escape as e
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"bench"))
import cards, acceptance, finish, graphics, adc_gate
def get(part):
    q=ROOT/part/"pages.json"
    return json.loads(q.read_text(encoding="utf-8-sig")) if q.exists() else []
def group(section,pages,base,tag):
    return [(section,p,base,tag) for p in pages]
def content():
    bench=cards.cards
    atlas,analog,digital=get("atlas"),get("analog"),get("digital")
    # Beginner phrasing for the print edition. Printed legends stay usable offline.
    plain={
        0:("白色主板上，哪个小口接电脑？","把带网线插座的一端朝自己。远端那个小口旁印着 CN1。板上的小帽像两孔插头，套在哪一对针上，就从哪一路取电。"),
        1:("给屏幕后面八根线贴名字","把屏翻到背面，让 Waveshare 字样正着读。左边带白色护墙的插座叫 J2；右边一排叫 J1 的小孔可帮助逐根查线。"),
        2:("翻过铜板，认共同的零点","测电压总要有一个比较的起点，这里叫“地”，写作 GND。两块板各是 50 × 80 mm；正面许多小铜方块互不相通，背面有大片相连的地铜。"),
        3:("八只金属脚，从哪一只开始数？","运放是处理、放大电压变化的小芯片。袋上 SOIC-8 说明两边各四脚。把有字的一面朝上，再找图示圆点或缺口。"),
        4:("三只脚的小黑粒，单独那只朝哪边？","这颗小件会把越过电源范围的电流引开，保护后面的输入。袋上要有 BAS70-04；一侧只有一只脚，两条保护支路在这里会合。"),
        6:("同样大的电阻，怎样拿对一袋？","电阻用来限制电流。袋上 Ω 读“欧”，kΩ 读“千欧”，1 千欧等于 1000 欧。0805 只说明外形大小；先读袋签再拿一颗。"),
        8:("四袋没有字的小片，怎样分？","电容能暂时存一点电；这些极小的电容用来微调快波的形状。袋上 pF 读“皮法”。同样大小和颜色的片，肉眼分不出是哪一袋。"),
        12:("会自己弹回，还是拨过去就停住？","圆按钮松手会弹回。拨钮拨过去会留在原位。给每种各拿一只，对照图从头部摸到背面的金属脚。"),
        18:("贴标签、束线、盖住裸铜","先给两端写上同一个名字；热缩管套住裸铜，扎带固定一束线。24 AWG 是所买电子线的粗细标号。"),
        20:("两根表笔和两个小钩怎样选？","平常读电压，把黑笔当起点，红笔去碰待测处。小钩能夹住一个焊点；限流电源能在电流超过设定值时压低输出。"),
        21:("一根线认出两台仪器","一台从圆口送出你指定的电压变化，另一台把收到的变化画在屏上。看端口的 CH1 或 C1 印字。"),
    }
    for i,(title,lead) in plain.items():
        if i<len(atlas):atlas[i]=dict(atlas[i],title=title,lead=lead)
    if len(digital)>16:
        digital[16]=dict(digital[16],lead="烧录就是把整套程序写进主板。已装 ST 下载器就由它写；Windows x64 找不到它时，脚本改用随包 OpenOCD。",fix="若报找不到板，先在设备管理器查 ST-LINK，再换已知可传数据的线。OpenOCD 的 Verified OK 表示写后核对通过。")
    if len(analog)>66:
        for i,cap,pin,ground in [(61,'C12','CN7-12 / PA6','CN7-8'),(62,'C22','CN9-7 / PB1','CN8-13')]:
            st=list(analog[i]['steps']);st[1:]=[f"从 {cap}.1 的 A 大孔引出一根带公针的信号线，贴签 {pin}，留在绝缘垫上。",f"从 {cap}.2 的 B 大孔引出带公针的短地线，贴签 {ground}。两根公针此时都不插主板。"]
            analog[i]=dict(analog[i],steps=st)
        steps=list(analog[66]['steps']);steps[0]="用短接帽或短导线把每只 BNC 的中心触点接到它自己的金属外圈；两路拨宽档。";analog[66]=dict(analog[66],steps=steps)
    if len(digital)>36:
        digital[36]=dict(digital[36],lead=digital[36]['lead'].replace('准备白板','初始化主板'))
        digital[32]=dict(digital[32],code="$a = Import-Csv test_data/run01/A.csv\n$b = Import-Csv test_data/run01/B.csv\n($a | Measure-Object ch1_code -Average).Average\n($b | Measure-Object ch1_code -Average).Average",steps=[x.replace("下方三行","下方四行") for x in digital[32]["steps"]])
        digital[35]=dict(digital[35],code="$m = Get-Content test_data/run01/C.json -Raw | ConvertFrom-Json\n$r = Import-Csv test_data/run01/C.csv\n$c = ($r | Measure-Object ch1_code -Average).Average\n$c * $m.slope_V_per_code[0] + $m.intercept_V[0]",steps=[x.replace("下列三行","下列四行") for x in digital[35]['steps']])
    # Keep already-made junctions identifiable on the as-built inspection sheets.
    for i,caption in {49:"复用数字接线章做好的红色分线。已做好的只验两支通断；缺少时才按下图制作。",58:"复用已接两只按钮的地分线；按下面的线号查通断，已接好的针留在原位。",63:"复用已经跑通的同一根屏线。断电后逐芯复读；已接到对应位置的线留在原位。",64:"继续对原来屏线的后四芯；松脱或错位才重接。",79:"用板端校准一章的两点原始记录复核下列数据；只补缺失的格。",80:"核对已保存的 CAL 和第三点；系数与记录一致时只做读回。",81:"从输入电阻实测页取四项记录，检查夹具接法；缺项再补测。"} .items():
        if i<len(analog):analog[i]=dict(analog[i],lead=caption+" "+analog[i]['lead'])
    if len(digital)>26:
        digital[24]=dict(digital[24],title="把两根线与这台板的实读对起来",lead="接入前先看本机留下的记录。若从这里直接翻入、两根采样针还悬空，先翻 A70，按图完成六组读数和断电插线。",steps=["找出 A70 写下的带负载 VDDA 和 VREFP，圈出较低值 L。","找出 CH1、CH2 在宽档与小档的六组波峰波谷记录；每行都要在 0 V 与 L 之间。","把板号与记录对上。缺一行就回到 A70 后对应的测量页。"],ok="记录确实来自眼前这台板，六行都能指给下一人看。")
        digital[25]=dict(digital[25],title="认出一根红线如何同时给两处供电",lead="这里复核已经完成的接线。两根信号线若已按前章插好，就留在原处。",steps=["关源并拔 CN1，等供电灯灭。","从板上 CN8-7 的唯一公针沿红线摸到分叉，一支到彩屏 VCC，另一支到模拟板 V0。","从模拟板地沿另一根线追到 CN10-3。再看屏地单独到 CN8-11。"],ok="一个供电孔只占一根针；两支红线的末端和两条地线都能点到。",fix="若同一母孔硬塞了两根针，断电回到分线制作页，换成已绝缘的一入二出。")
        digital[26]=dict(digital[26],title="用排针旁的数字复查两个采样孔",lead="USB 已拔、信号源输出已关。已在前端页插好的四个接头，现在只沿标签复读。",steps=["从 CH1 标签找到 CN7-12 的 PA6，再找到这一路小电容的地 CN7-8。","从 CH2 标签找到 CN9-7 的 PB1，再找到对应的地 CN8-13。","如果有孔必须重插，先确认灯灭，再对着图上两列孔的数字数格。"],ok="每个信号接到自己那一侧，每个紧邻信号的小电容有独立回地。",fix="没有通过前端实测就别插两路信号。回 A70 用参考仪核线尾的最高与最低电压。")
    if len(digital)>27:
        digital[27]=dict(digital[27],steps=["沿已接的 SW1.B中 线找到右下 CN10 右列第 2 格（4，PE9）。","沿已接的 SW2.B中 线找到同组右列第 3 格（6，PE11）。","断电用蜂鸣档测 B中 到地：拨小档响，拨宽档停；B宽的空脚已包住。"])
    if len(digital)>5:
        digital[5]=dict(digital[5],fix=digital[5]["fix"]+" 也可先在随包「拔线与JP2演练.html」试一次。")
    rows=group("借用仪器，认出第一条波",bench[:6],None,"台面准备")
    def ab(name,low,high):return group(name,analog[low:high],ROOT/"analog","模拟与装配")
    def db(name,low,high):return group(name,digital[low:high],ROOT/"digital","主板与程序")
    rows+=group("立体认件图鉴（按需查）",atlas,ROOT/"atlas","立体图鉴")
    rows+=ab("在练习板上焊好第一颗",0,6)
    rows+=db("断电、接彩屏与下载程序",0,24)
    rows+=ab("在铜格板上摆放两路器件",6,24)
    rows+=ab("按格数焊好全部桥线",24,48)
    rows+=ab("面板线束与逐级通电",48,69)
    rows+=group("面板线束与逐级通电",adc_gate.prepare,None,"模拟与装配")
    rows+=ab("量过波峰波谷，再插主板",69,70)
    rows+=group("量过波峰波谷，再插主板",adc_gate.swings,None,"模拟与装配")
    if len(analog)>70:
        analog[70]=dict(analog[70],title="插好采样线，再恢复供电",lead="两路宽档和小档的六组高低读数都已通过，采样针已经在断电时插好。按图复核收尾。",steps=["保持信号源输出关闭，两路都拨回宽档。","把 USB 数据线接回 CN1，让主板成为唯一电源。","用直流电压档复量参考点和两路静态中点，按前页的零输入读数对照。"],ok="两路静态中点约 1.65 V，参考点约 1.32 V 和 1.65 V。",fix="静态值异常先拔 USB，再让 ADC 针悬空，从前端零点页查起。")
    rows+=ab("量过波峰波谷，再插主板",70,72)
    rows+=db("整机接入、抓帧与校准",24,36)
    rows+=db("沿一帧读懂完整参考代码",36,42)
    names=["同一输入，两台表一起看","四个基本波形","高频和微小信号","占空比、偏置与有效值","把两个频率分开看","双路相位与输入电阻","脱离电脑，完成交付"]
    for i,name in enumerate(names):
        if i==6:
            rows+=ab("复核前端与扫频结果",78,84)
            rows+=ab("开孔、装盒与闭盖检查",72,78)
        rows+=group(name,bench[(i+1)*6:(i+2)*6],None,"整机验收")
    teaching = json.loads((ROOT / "teaching.json").read_text(encoding="utf-8"))
    if len(teaching) != len(rows):
        raise ValueError("The teaching edition must cover every illustrated page")
    revised = []
    for i, (section, page, folder, tag) in enumerate(rows, 1):
        lesson = teaching[str(i)]
        actions, observations = zip(*lesson["steps"])
        test_label = re.match(r"^([BHSDRFP][1-4]) ·", page["title"])
        page = dict(page, title=lesson["title"], lead=lesson["lead"],
                    test_label=test_label[1] if test_label else "",
                    steps=actions, observations=observations, fix=lesson["fix"])
        section = {
            "整机接入、抓帧与校准": "让主板读到电压并换算成伏数",
            "沿一帧读懂完整参考代码": "跟着一次测量读程序",
            "复核前端与扫频结果": "换几个频率，再检查前端板",
            "立体认件图鉴（按需查）": "看图找零件",
            "面板线束与逐级通电": "接好面板上的线，再给前端板通电",
        }.get(section, section)
        revised.append((section, page, folder, tag))
    return revised

STYLE="""
@page{size:A4;margin:0}*{box-sizing:border-box}html,body{padding:0;margin:0;color:#172e38;font-family:'Microsoft YaHei','Noto Sans CJK SC',sans-serif}
.page{position:relative;width:210mm;height:297mm;break-after:page;padding:12mm 15mm 14mm 15mm;overflow:hidden;background:white}
.page:last-child{break-after:auto}.bar{display:flex;align-items:center;justify-content:space-between;border-top:2.5mm solid #124b52;padding-top:3mm;color:#285962;font-size:13px;letter-spacing:.045em}
h1{font-size:31px;line-height:1.24;letter-spacing:-.025em;margin:4mm 0 2mm;font-weight:700}.lead{font-size:16px;line-height:1.54;margin:0 0 3mm;color:#334e56}
figure{width:100%;height:94mm;margin:0;border:1px solid #cfdfda;background:#fafcfb;border-radius:5px;display:flex;align-items:center;justify-content:center;overflow:hidden}
figure>svg,figure>img{height:100%;max-width:100%;width:100%;object-fit:contain;display:block}
.fignote{font-size:12px;color:#49666d;margin:1mm 0}
ol{list-style:none;counter-reset:n;padding:0;margin:2mm 0 2mm}li{counter-increment:n;display:grid;grid-template-columns:7mm 1fr;gap:2mm;align-items:baseline;font-size:19px;line-height:1.55;padding:1.5mm 0;border-bottom:1px solid #e4eae7;overflow-wrap:anywhere}li:before{content:counter(n,decimal-leading-zero);font:600 15px Consolas,monospace;color:#176b70}
.state{display:grid;grid-template-columns:24mm 1fr;border-left:3px solid #297258;background:#eef7ef;margin-top:1.5mm;padding:2mm 3mm;font-size:15px;line-height:1.47}.state b{color:#215d47}.fix{border-color:#bd6a38;background:#fcf3e8}.fix b{color:#8c4d28}
pre{margin:2mm 0;padding:2.5mm 3.5mm;background:#193944;color:white;font:15px/1.35 Consolas,'Microsoft YaHei',monospace;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:4px}
.foot{position:absolute;bottom:6mm;left:15mm;right:15mm;display:flex;justify-content:space-between;border-top:1px solid #8ca8a6;padding-top:2.2mm;font-size:12px;color:#3f5960}.foot strong{font:700 20px/1 Consolas;color:#144851}
.gate .bar{border-color:#397957}.note{margin-top:2.6mm;font-size:13px;line-height:1.5;color:#43595b}.toc{display:grid;grid-template-columns:1fr 1fr;align-content:center;gap:2mm 5mm;padding:2mm 4mm;width:100%;height:100%}.toc a{display:flex;justify-content:space-between;align-items:baseline;gap:3mm;font-size:14px;text-decoration:none;color:#144b54;padding:2mm 0;border-bottom:1px solid #c4d5cf}.toc a b{white-space:nowrap;color:#527568;font:700 14px Consolas}a{color:#07576c}
.cover .bar{border-color:#d1924a}.cover h1{font-size:41px;letter-spacing:-.05em}.cover .lead{max-width:93%}
.tight .lead{font-size:15px}.tight li{font-size:16px;line-height:1.45}.tight figure{height:85mm}.compact figure{height:67mm}.compact li{padding:1.05mm 0}.compact .lead{line-height:1.42}.compact .state{padding:1.4mm 2.4mm;}
.page:has(.toc) figure{height:106mm}.toc{grid-template-rows:repeat(10,minmax(0,1fr));align-content:stretch;gap:0 5mm;padding:3mm 4mm}.toc a{padding:0;align-items:center;line-height:1.25;font-size:15px}
@media screen{body{background:#d9e3e2}.page{margin:4mm auto;box-shadow:0 3px 10px #758e8d}}
"""
STYLE += """
.page li .observation{display:block;color:#196958;font-size:.92em;line-height:1.4;margin-top:2px}
.page li{line-height:1.35;font-size:17px;padding:1.15mm 0}
.page .lead{font-size:16px;line-height:1.4}
.compact li{font-size:15.3px;line-height:1.3;padding:.75mm 0}
.compact figure{height:63mm}
.compact pre{font-size:13.5px}
"""

def normalize_code(c):return "\n".join(c) if isinstance(c,list) else c
def page_html(rows):
    sections=[]
    for i,(name,*_) in enumerate(rows):
        if not sections or sections[-1][0]!=name:sections.append([name,i+1,i+1])
        sections[-1][2]=i+1
    toc=''.join('<a href="#p%d">%s<b>%02d–%02d</b></a>'%(a,e(n),a,b) for n,a,b in sections)
    codes={}
    for j,(_,pg,folder,_) in enumerate(rows,1):
        if folder in (ROOT/'digital',ROOT/'analog'):
            m=re.search(r'(\d+)',Path(pg['art']).stem)
            if m:codes[('D' if folder==ROOT/'digital' else 'A')+str(int(m[1]))]=j
    def cross(text):
        def replace(m):
            value=m[0]
            return '<a href="#p%d">%s（P%d）</a>'%(codes[value],value,codes[value]) if value in codes else value
        return re.sub(r'(?<![A-Za-z0-9])[AD][1-9][0-9](?![A-Za-z0-9])',replace,e(text))
    results=[]
    for idx,(section,p,base,tag) in enumerate(rows,1):
        steps=p['steps'];assert 1<=len(steps)<=6,(idx,len(steps))
        role=p['role']; assert set(role)<=set('ABC') and role
        if base:
            img=base/p['art']
            dat=img.read_bytes()
            if img.suffix.lower()=='.svg':
                from xml.etree import ElementTree as ET
                ET.fromstring(dat)
            typ={'.svg':'svg+xml','.png':'png','.jpg':'jpeg'}[img.suffix.lower()]
            fig='<img alt="'+e(p['title'],quote=True)+'" src="data:image/'+typ+';base64,'+base64.b64encode(dat).decode()+'">'
        elif idx==1:fig=(ROOT/'bench'/'cover.svg').read_text(encoding='utf8')
        elif p['diagram'][0]=='toc':fig='<div class="toc">'+toc+'</div>'
        else:fig=graphics.make(p['diagram'])
        if idx==1: title="示波器整机操作手册"
        else:title=p["title"]
        notes=''
        if p["test_label"]:
            notes=f'<div class="note">{p["test_label"]}　实验室仪器读数 __________　作品小屏读数 __________<br>相差多少（带单位）__________　照片名 __________</div>'
        if p['gate']:notes='<div class="note">实读或图名 ________________________　通过 □　回到页 ______　记录人 ______</div>'
        cid=next((code for code,num in codes.items() if num==idx),'')
        fn='在电脑的 Acrobat Reader 里点图可以转动模型。也可以打开操作包里的「立体图鉴/index.html」。' if base==ROOT/'atlas' else ''
        code=p.get('code'); code=normalize_code(code) if code else ''
        kind=('gate ' if p['gate'] else '')+('cover ' if idx==1 else '')+('tight ' if sum(map(len,steps))+len(p['lead'])+len(p['fix'])+len(p['ok'])>265 or code else '')
        html=f'<section id="p{idx}" class="page {kind}"><header class="bar"><b>E² 杯　/　{e(tag)}　{cid}</b><span>{e(section)}　·　{" + ".join(role)}</span></header><h1>{e(title)}</h1><p class="lead">{cross(p["lead"])}</p><figure>{fig}</figure>'
        if fn:html+='<div class="fignote">'+fn+'</div>'
        html+='<ol>'+''.join('<li><span>'+cross(a)+'<span class="observation">'+cross(result)+'</span></span></li>' for a,result in zip(steps,p["observations"]))+'</ol>'
        if code:html+='<pre>'+e(code)+'</pre>'
        html+=f'<div class="state fix"><b>对不上时</b><span>{cross(p["fix"])}</span></div>{notes}'
        html+=f'<footer class="foot"><span>E‑2‑SCOPE　　A 唐宽侖　　B 潘榕　　C 李中天</span><strong>{idx:03d} / {len(rows):03d}</strong></footer></section>'
        results.append(html)
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>示波器整机操作手册</title><style>'+STYLE+'</style><body>'+''.join(results)+'</body></html>', sections
if __name__=="__main__":
    rows=content()
    output=Path(sys.argv[1]);output.mkdir(exist_ok=True,parents=True)
    html,sections=page_html(rows)
    (output/'book.html').write_text(html,encoding='utf8')
    data=[dict(page=i,section=s,title=p['title'],role=p['role'],gate=p['gate'],steps=len(p['steps']),parts=p.get('parts',[])) for i,(s,p,_,_) in enumerate(rows,1)]
    (output/'index.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
    (output/'sections.json').write_text(json.dumps(sections,ensure_ascii=False),encoding='utf8')
    print("pages",len(rows),"roles",Counter(k for _,p,_,_ in rows for k in p['role']),"gates",[i for i,(_,p,_,_) in enumerate(rows,1) if p['gate']])
