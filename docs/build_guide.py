"""Rebuild the offline project book from the team's Markdown (mistune + bs4).
Usage: python docs/build_guide.py. Reading the generated HTML requires only a browser.
"""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, unquote
import os
import mistune
from bs4 import BeautifulSoup

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
render_md=mistune.create_markdown(plugins=["table"])
def section_text(name):
    path=ROOT/name
    tree=BeautifulSoup(render_md(path.read_text(encoding="utf-8-sig")),"html.parser")
    first=tree.find("h1")
    if first:first.decompose()
    for a in tree.find_all("a",href=True):
        uri=urlsplit(a["href"])
        if uri.scheme or not uri.path:continue
        target=(path.parent/unquote(uri.path)).resolve()
        a["href"]=Path(os.path.relpath(target,HERE)).as_posix()+(("#"+uri.fragment) if uri.fragment else "")
    for table in tree.find_all("table"):
        wrapper=tree.new_tag("div",attrs={"class":"table-scroll"});table.wrap(wrapper)
    return str(tree)
def card(text):return render_md(text)
def port_diagram():
    return """<figure><svg viewBox="0 0 760 185" role="img" aria-labelledby="ref-wiring"><title id="ref-wiring">发生器 CH1 OUT 经实验室 BNC 直连线接到参考示波器 CH1 IN</title>
    <rect x="18" y="25" width="238" height="123" rx="10" fill="#edf4f2" stroke="#49726d" stroke-width="2"/><rect x="504" y="25" width="238" height="123" rx="10" fill="#edf4f2" stroke="#49726d" stroke-width="2"/>
    <g font-family="Microsoft YaHei, sans-serif" fill="#142d2f" font-size="20" font-weight="600"><text x="36" y="55">信号发生器</text><text x="526" y="55">参考示波器</text></g>
    <g fill="none" stroke="#087f71" stroke-width="3"><path d="M36 97h14V77h25v20h25V77h25v20h15"/><path d="M604 97h13V77h22v20h22V77h22v20h15"/></g>
    <g fill="#fff" stroke="#274949" stroke-width="3"><circle cx="218" cy="98" r="12"/><circle cx="542" cy="98" r="12"/></g>
    <g fill="none" stroke="#617b77" stroke-width="1.5"><circle cx="218" cy="98" r="16"/><circle cx="542" cy="98" r="16"/></g><path d="M218 98H542" fill="none" stroke="#315857" stroke-width="7"/><path d="M218 98H542" stroke="#f1bf58" stroke-width="2"/>
    <g font-family="Microsoft YaHei, sans-serif" text-anchor="middle" fill="#244143" font-size="16"><text x="380" y="82">实验室 BNC 公对公线</text><text x="210" y="132">CH1 OUT</text><text x="550" y="132">CH1 IN</text><text x="380" y="174">芯线传信号，外层是两端共同的地</text></g></svg></figure>"""
def body(id,title,subtitle,markup):
    return f'<section id="{id}" aria-labelledby="{id}-h"><header><p>{escape(subtitle)}</p><h2 id="{id}-h">{escape(title)}</h2></header>{markup}</section>'
def grid(items):
    return '<div class="cards">'+''.join(f'<a href="{url}"><strong>{name}</strong><span>{desc}</span></a>' for url,name,desc in items)+'</div>'
def details(summary,content):return f"<details><summary>{summary}</summary>{content}</details>"
first_md=BeautifulSoup(section_text("experiments/00-first-lab.md"),"html.parser")
ascii_diagram=first_md.find("pre")
if ascii_diagram:ascii_diagram.decompose()
intro=first_md.find("p")
if intro:intro.decompose()
first=('<p class="borrow"><strong>先借齐三件</strong>　信号发生器、参考示波器、BNC 公对公线一根。</p>'
       +port_diagram()+
       '<p class="missing"><strong>缺线或缺仪器</strong>　只认端口、预演面板，记录缺件，实读栏填「未测」。</p>'
       '<p><strong>有线就开始。</strong> A 先关发生器输出。确认图上两端后接线，B 核示波器输入设置，C 准备记录。</p>'+str(first_md))
hardware=grid([("../hardware/ASSEMBLY.html","打开硬件装配台","认方向、查焊盘、看每级测点"),("../hardware/FINAL_BOM.md","实购物料","按供货渠道与数量核袋")])+card("""
### 在参赛板碰到主板之前

1. 练习板用富余阻容、转接板练定位和通断。参赛板按装配图逐网焊接，三颗运放分别用于 CH1、CH2、参考缓冲，另两颗留作备用。
2. 所有电源断开，核实 BNC 壳到公共地、中心到输入限流电阻、相邻焊盘之间没有短路。拨动六脚开关，用通断档找实际公共端。电气针序以图和实物丝印为准。
3. 单独给模拟板上低压电，ADC 引脚先断开。按图测供电与 1.32 V、1.65 V 参考。零输入时两路各级应接近设计中点；异常先查电源、开关和参考，不连接采集脚。
4. 用宽档小幅正弦，比较输入口、一级输出、二级输出、采集线末端。确认最大、最小电压都在主板允许范围，关输出、断电后再接 CH1。CH2 同样单独做一遍。
""")
bring=card("""
### 从第一根输入线到本机读数

|顺序|做什么|过关才继续|
|---|---|---|
|1|依硬件装配台核准供电跳线，主板用 USB 数据线和 ST-LINK 烧录。单独验证屏亮、文本方向、拨钮和按键。|屏显示 RUN、有实际采样/等待状态；不接信号时允许 WAIT。白屏先查屏 VCC、地、复位与 CS/DC。|
|2|前端已通过独立验收后，在关输出、整机断电状态下接 CH1 至 PA6，地随信号接回。重新上电，选择宽量程。|先核线两端，不凭线色识别；板号和量程与屏幕读回一致。|
|3|给 CH1 和参考仪同端输入 **200 Hz、1.00 Vpp、零偏置正弦**，开启发生器。看本机屏的 SINE、频率、峰峰值和稳态波形。|屏上有 2–5 个稳定周期。参考端读数、装置读数、屏摄和帧保存在同一记录下。初次 NOMINAL 读数只用于联通，校准后再评精度。|
|4|关闭输出后换到 CH2，复核高/低半字、两通道读回与图上颜色。然后同源分路、同档，先验零相，再设已知角度。|曲线共用同一触发与时轴。相位字段无效时先查两路有效幅度、同频与同档。|
|5|用两点稳态电压分别标定每通道、档位、位深，第三点独立复核。保存至本机，复位再读系数。|实测版与设计默认值分列。系数、参考仪和板号可以追溯。|
|6|跑全点卡，保留失败与复测。装箱前试排 BNC、屏、USB、按键、开关和线的弯折空间。装箱后用自备 5 V 独立冷启、重复关键点。|屏幕脱离电脑仍可操作，比较箱内外噪声/频响，记录最慢换信号时间。|
""")+grid([("../software/README.md","校准和抓取一帧","两个真实直流点、独立第三点、DUMP 与回放"),("../test_data/records.csv","打开空白记录","参考值、装置读数、误差与证据")])
prompts=card("进场前选预实验助手；站到台边后开一个新会话，使用现场助手。展开即可复制整段。")+details("预实验副控 · 准备器材和空记录",section_text("experiments/prompts/prelab.md"))+details("现场实验副控 · 每轮一个动作",section_text("experiments/prompts/bench.md"))
pages=[
("first","首次到台","首次实验 · 预计采购件全部未到","用台式仪器取得第一组真实读数",first),
("assembly","制作接线","制作与接线","从练焊到参赛前端",hardware),
("flash","编译烧录","编译与烧录","对应源码、镜像、下载校验与脱机启动",section_text("firmware/README.md")),
("bringup","联调校准","联调与校准","从第一通道走完整条信号链",bring),
("bench","全题测试","全题测试与排障","以端口实读值判定每一项",section_text("experiments/EXPERIMENT_ROADMAP.md")),
("code","代码解读","代码逐块解读","从原始样本追到屏上的数字",section_text("docs/CODE_GUIDE.md")),
("tools","副控与交接","实验助手与证据交接","直接复制到队员手头的 AI",prompts+details("怎么保存一次实验",section_text("test_data/README.md"))+details("个人记录和赛前答辩",section_text("team/README.md")))]
css="""*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#173338;background:#f3f4ee;font:16px/1.7 'Microsoft YaHei UI','PingFang SC',sans-serif}a{color:#086d63;font-weight:600}a:focus-visible,summary:focus-visible,button:focus-visible{outline:3px solid #b77112;outline-offset:3px}.mast{background:#10393b;color:white;padding:22px max(5%,calc((100vw - 1060px)/2)) 25px}.mast small{font:600 13px/2 Consolas,monospace;letter-spacing:.09em;color:#f4c767}.mast h1{font-size:clamp(27px,4vw,45px);line-height:1.18;margin:7px 0}.mast p{margin:9px 0 0;color:#c9e0dc}.wrap{max-width:1100px;margin:auto;padding:18px 20px 65px}nav{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px;align-items:center}nav a,button,summary{cursor:pointer}nav a,.print{border:1px solid #bdd0c8;border-radius:6px;padding:5px 12px;background:#fff;font-size:14px;text-decoration:none;color:#234b46}nav a[aria-current=page]{background:#15594e;border-color:#15594e;color:white}.print{margin-left:auto}section{background:#fff;border:1px solid #d8e1d9;padding:clamp(14px,3.4vw,36px);border-radius:12px;margin-bottom:15px}section>header{border-bottom:2px solid #b6d4c9;padding-bottom:12px;margin-bottom:18px}section>header p{margin:0;font-weight:600;color:#3b5954;font-size:14px}h2,h3,h4{line-height:1.4;color:#143f3f}section>header h2{margin:5px 0 0;font-size:clamp(24px,3vw,34px)}h3{margin-top:27px}h2{font-size:22px}li{margin:4px 0}.table-scroll{overflow-x:auto;max-width:100%}table{width:100%;border-collapse:collapse;font-size:15px;margin:14px 0 20px}th,td{padding:9px 12px;text-align:left;vertical-align:top;border-bottom:1px solid #cedcd5}th{background:#e4eee7;color:#234b43}pre{background:#eef3ef;padding:14px;border-radius:6px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}code{font: .94em/1.55 Consolas,'Microsoft YaHei',monospace}figure{margin:12px 0;background:#f8faf6;border-radius:8px}svg{display:block;width:100%;max-height:185px}.borrow,.missing{padding:10px 14px;border-radius:6px}.borrow{background:#e6f2ed;border-left:4px solid #267c69}.missing{background:#fff3d5;border-left:4px solid #ba761f}.table-scroll{border-radius:6px}.cards{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}.cards a{border-left:4px solid #2c8978;background:#eef5ef;flex:1 1 220px;padding:12px 16px;text-decoration:none}.cards a strong,.cards a span{display:block}.cards a span{font-size:14px;font-weight:400;color:#45665e}details{padding:10px 13px;background:#f4f7f1;border-radius:6px;margin:9px 0}summary{font-weight:700}button.copy{border:1px solid #95ada4;background:white;color:#21564c;border-radius:5px;padding:6px 10px}strong{color:#214e46}footer{padding:12px 0;color:#4e635c}footer a{margin-right:16px}@media(max-width:650px){.wrap{padding:12px 8px 30px}.mast{padding:17px 16px}section{border-radius:8px}th,td{padding:6px 5px;font-size:13px}nav a{padding:4px 8px}.print{margin-left:0}}@media print{body{background:white;color:black;font-size:10pt}.mast{background:white;color:black;padding:0}.mast small,.mast p,nav,footer,button{display:none}.wrap{max-width:none;margin:0;padding:0}section{border:0;padding:0}section[hidden]{display:none}tr,figure{break-inside:avoid}table{font-size:9pt}a{text-decoration:none;color:black}pre{white-space:pre-wrap}}"""
js="""const sections=[...document.querySelectorAll('main section')], links=[...document.querySelectorAll('nav a')];function show(){let id=location.hash.slice(1);if(!sections.some(s=>s.id===id))id='first';for(const s of sections)s.hidden=s.id!==id;for(const a of links){if(a.hash==='#'+id)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}}window.addEventListener('hashchange',show);show();for(const a of links)a.addEventListener('click',e=>{e.preventDefault();history.pushState(null,'',a.hash);show();window.scrollTo({top:0,behavior:'instant'})});window.addEventListener('popstate',show);document.querySelector('.print').onclick=()=>window.print();document.querySelectorAll('#tools pre').forEach(pre=>{const btn=document.createElement('button');btn.type='button';btn.className='copy';btn.textContent='复制提示词';pre.before(btn);btn.onclick=async()=>{try{await navigator.clipboard.writeText(pre.textContent);btn.textContent='已复制'}catch(e){const r=document.createRange();r.selectNodeContents(pre);const s=window.getSelection();s.removeAllRanges();s.addRange(r);btn.textContent='已选中，请复制'}}});"""
nav="".join(f'<a href="#{id}">{short}</a>' for id,short,*_ in pages)
html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E-2-Scope · 实验项目书</title><style>'+css+'</style><body><div class="mast"><small>E-2-SCOPE / 上海海事大学</small><h1>双通道示波器 · 实验项目书</h1><p>首次测量、制作与接线、固件下载和全题验收</p></div><div class="wrap"><nav aria-label="操作章节">'+nav+'<button class="print">打印当前卡</button></nav><main>'+''.join(body(id,title,sub,markup) for id,short,title,sub,markup in pages)+'</main><footer><a href="../README.md">仓库首页</a><a href="../reference/NAVIGATION.md">官方材料</a><a href="../project/PROJECT_STATUS.md">验证范围</a></footer></div><script>'+js+'</script></body></html>'
(HERE/'PROJECT_GUIDE.html').write_text(html,encoding="utf8",newline="\n")
