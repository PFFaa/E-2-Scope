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

import json,sys
sys.path.insert(0,str(ROOT/"manual_src"))
import field
MAKERS=[('ST 板级手册', 'https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf'), ('TI OPA2320', 'https://www.ti.com/lit/ds/symlink/opa2320.pdf'), ('Nexperia BAS70-04', 'https://assets.nexperia.com/documents/data-sheet/BAS70-04.pdf'), ('BusBoard 原板', 'https://www.busboard.com/node/70'), ('微雪 18366', 'https://www.waveshare.com/product/displays/lcd-oled/2.4inch-lcd-module.htm'), ('微雪 J1 原理图', 'https://files.waveshare.com/upload/1/18/2.4inch_LCD_Module_Sch.pdf')]
CSS="""
*{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;background:#f2f5f4;color:#112e3a;font:17px/1.76 'Microsoft YaHei UI','PingFang SC',sans-serif;overflow-wrap:anywhere}
a{color:#06665d;text-underline-offset:4px}header{background:#103637;color:#fff;padding:24px 5vw}
header>*{max-width:1100px;margin:auto}header small{color:#b3dcd2;display:block;letter-spacing:.12em}
header h1{font-size:clamp(24px,3vw,34px);margin:3px auto 5px}header a{color:#cdfbe9}
main,nav,footer{max-width:1150px;margin:auto;padding:16px 22px}nav,footer,.choices{display:flex;flex-wrap:wrap;gap:8px}nav{padding-bottom:0}
nav a,.choices a,button{display:inline-block;padding:7px 14px;border-radius:8px;background:#fff;color:#17494c;text-decoration:none;border:1px solid #c9deda;cursor:pointer;font:inherit}
[aria-current=page],.choices .main{background:#095e55;color:#fff}
main>section{background:#fff;border:1px solid #dce6e4;border-radius:16px;padding:clamp(15px,3vw,30px)}
header p{font-size:.94rem}h2{font-size:1.38em;margin:.4em 0}h3{font-size:1.12em;color:#075957}summary{cursor:pointer;font-weight:650}
details,.note{padding:13px 17px;border:1px solid #d8e6e3;border-radius:9px;margin:12px 0}
details[open]>summary{border-bottom:1px solid #cdded8;padding-bottom:.65em;margin-bottom:.85em}
figure{margin:.6em 0}figcaption{font-size:.9em}img{width:100%;display:block}li{margin:.6em 0}ol,ul{padding-left:1.5em}
.note{background:#e9f4ee;color:#0b534a;border:0}.warn{background:#fff2dc;color:#763714}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,265px),1fr));gap:12px}.tiles>a{padding:14px;border-radius:10px;background:#edf5f4;text-decoration:none;display:block}
.tiles small,li span{display:block;color:#286154}.tiles a:hover{background:#ddefe6}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start}.pair>*{min-width:0}
.table-scroll{overflow:auto;max-width:100%;margin:1em 0}table{min-width:100%;font-size:16px;border-collapse:collapse}
th,td{text-align:left;vertical-align:top;padding:10px;border:1px solid #dbe5e3;min-width:8em}th{background:#e5f1ed}
pre,code{font: .96em/1.65 Consolas,'Cascadia Mono',monospace;white-space:pre-wrap;overflow-wrap:anywhere}
pre{padding:1em;color:#fff;background:#16363a;border-radius:9px}input{border-radius:7px;font:inherit;padding:10px;width:100%;min-width:0;border:1px solid #829a9a}
[hidden]{display:none!important}a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #b15614}
@media(max-width:820px){.pair{grid-template-columns:1fr;gap:8px}body{font-size:16px}main,nav,footer{padding:12px}nav a,button,.choices a{padding:7px 10px;font-size:.94rem}header{padding:17px}details{padding:11px}}
@media print{header,footer,nav,button,.choices{display:none}main,main>section{padding:0;border:0}body{font:11pt/1.45 sans-serif}img{max-height:112mm;object-fit:contain}li,figure,tr{break-inside:avoid}th,td{min-width:0;font-size:9pt;padding:5px}.table-scroll{overflow:visible}.note{border:1px solid #aaa}.tiles{grid-template-columns:1fr 1fr}}
"""
JS="""
const q=s=>Array.from(document.querySelectorAll(s)),root=document.querySelector("main")
const show=()=>{
 let k=location.hash.slice(1),section=document.getElementById(k)
 if(!section||section.tagName!=='SECTION')section=root.querySelector("section")
 q("main>section").forEach(s=>s.hidden=s!==section)
 for(const a of q("nav a")){a.removeAttribute("aria-current");if(a.hash==="#"+section.id)a.setAttribute("aria-current","page")}
 document.title=(section.querySelector('h2')?.textContent||'操作说明')+' · E² Scope'
 window.scrollTo(0,0)
}
addEventListener('hashchange',show)
document.getElementById('print').onclick=()=>print()
const box=document.getElementById('find')
if(box)box.oninput=()=>{const k=box.value.trim().toLowerCase();for(const a of q('[data-key]'))a.hidden=!(a.dataset.key+' '+a.textContent).toLowerCase().includes(k)}
show()
"""
def a(href,label,cls=''):
    return f'<a class="{cls}" href="{escape(href)}">{escape(str(label))}</a>'
def buttons(*items):return '<div class="choices">'+''.join(items)+'</div>'
def details(t,c):return '<details><summary>'+escape(t)+'</summary>'+c+'</details>'
def note(s,c=''):return f'<p class="note {c}">{escape(s)}</p>'
def image(url,alt):
    return f'<figure><a target="_blank" href="{url}" rel="noopener"><img alt="{escape(alt)}" loading="lazy" src="{url}"></a><figcaption>{escape(alt)} · 点击看大图</figcaption></figure>'
def markup(title,subtitle,blocks,footer,extra=None):
    nav=''.join(a('#'+k,t)for k,t,_,_ in blocks)
    body=''.join(f'<section id="{k}"'+(' hidden' if j else '')+'><h2>'+escape(label)+'</h2>'+txt+'</section>' for j,(k,_,label,txt) in enumerate(blocks+(extra or [])))
    return ('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>'+title+'</title><style>'+CSS+'</style><body><header><small>E² SCOPE　/　双通道示波器</small><h1>'+title+'</h1><p>'+subtitle+'</p></header><nav aria-label="按部件找图">'+nav+
    '<button id="print">打印当前页</button></nav><main>'+body+'</main><footer>'+footer+'</footer><script>'+JS+'</script></body></html>\n')
def assembly(d,pack=False):
    def ops(n):return a('../docs/PROJECT_GUIDE.html#p'+str(n),f"图 {n} · "+d['cards'][n-1]['title'])
    def group(*ns):return buttons(*(ops(n) for n in ns))
    def fig(file,label):return image('drawings/'+file+'.svg',label)
    def cols(*figs):return '<div class="pair">'+''.join(figs)+'</div>'
    atlas='../立体图鉴/index.html' if pack else '../整机操作包/立体图鉴/index.html'
    blocks=[
    ('prep','手里的东西','白插头留在屏上，先看主板那一头',
      note('认过的器件、做好的分线和已焊好的部分都保留。只查未确认的地方。')+group(3,5,7,8,11)+
      cols(image('../manual_src/field_art/08.svg','伸出的针与带孔的插头'),image('../manual_src/field_art/09.svg','按屏线端头只看其中一行'))+buttons(a(atlas,'转动器件看方向'),a('FINAL_BOM.md','采购与用途'),a('drawings/print.pdf','打开全部装配图'))),
    ('map','输入小板','把 G0 中心孔和上边箭头对准实物',
      group(15,16,17,18,19,20,21)+cols(fig('pads-top','正面看芯片缺口与第一脚'),fig('pads-bottom','绕竖边翻面后核对背面'))+
      fig('wires-top','正面短线。图上编号对应下面的线号表')+buttons(a('drawings/tables.html','查两端和旁边的孔'),a('drawings/pins.csv','逐脚表'),a('drawings/jumpers.csv','全部 56 根短线'))+group(*range(22,32))),
    ('wire','屏与开关','两路真实接线，分别核对',
      group(12,13,14,32,33,34,35,36)+cols(fig('channel-1','左侧第一路'),fig('channel-2','右侧第二路'))+fig('common','两路共用的供电、按键和显示')+buttons(a('../project/INTERFACE_CONTROL.md','引脚和源码对照'))),
    ('power','分开上电','先分别检查，再由主板给输入板供电',
      note('不要把台式电源和主板的 3.3 伏同时接到 V0。供电变化前先关输出并撤掉两只夹子。','warn')+group(40,51,52,53,54,55)+
      image('../manual_src/field_art/59.svg','在未接主板的两根信号针上量六组数')+group(56,57,58,59,60,61)+note('最小值要高于 0 伏并留出仪器误差。最大值加上误差要低于 VDDA 和 VREFP 中的较小值。六组都通过才断电接信号针。')),
    ('cal','校准','两通道、宽小两档、两种精度',
      note('先核对现有系数。只改不能用的行。用没有参加计算的第三点核验。')+group(62,63,65,66,67,68,69)+buttons(a('TECHNICAL_REVIEW.md','对照电路计算'),a('../software/README.md','电脑怎样读一批采样'))),
    ('case','机盒','先在盒里试放，核对实际尺寸再开孔',
      group(87,88,89,90)+fig('enclosure','按实物复核板高、螺柱和接口位置。不要按屏幕显示尺寸钻孔')),
    ('fault','排查和依据','从最早不对的地方查起',group(4,47,64,86)+section_text('experiments/BENCH_SESSIONS.md').replace('../hardware/ASSEMBLY.html','#prep').replace('../整机操作包/示波器整机操作手册.pdf','../docs/PROJECT_GUIDE.html')+
      details('查厂商文件',buttons(*(a(url,label) for label,url in MAKERS))))]
    return markup('硬件装配图','点部件找对应接头。需要更多步骤时，点带编号的图。',blocks,buttons(a('../docs/PROJECT_GUIDE.html','返回图文项目书'),a('drawings/tables.html','按线号找孔位')))
def guide(d,pack=False):
    cards=d['cards']
    def op(n,title=None,cls=''):return a('#p'+str(n),title or f"图 {n} · "+cards[n-1]['title'],cls)
    def group(*ns):return buttons(*(op(n) for n in ns))
    def pick(k):return a('../hardware/ASSEMBLY.html#'+k,'展开硬件图')
    atlas='../立体图鉴/index.html' if pack else '../整机操作包/立体图鉴/index.html'
    def adapted(name):
        s=section_text(name)
        return s.replace('../整机操作包/示波器整机操作手册.pdf#page=85','#p85').replace('../整机操作包/示波器整机操作手册.pdf','#index').replace('../project/PROJECT_STATUS.md','#first').replace('../README.md','#first') if pack else s
    def select(items):
        return '<div class="tiles">'+''.join(f'<a href="#p{n}"><strong>{label}</strong><small>图 {n}　{cards[n-1]["title"]}</small></a>'for n,label in items)+'</div>'
    entries=[(8,'我有屏线，还没看清线头'),(11,'分线已经做好'),(15,'我在做两路输入板'),(38,'我想核对准备写入的程序'),(43,'屏已经亮了'),(51,'准备给小板单独上电'),(59,'我要核实能不能接信号针'),(65,'我已有一批读数'),(85,'我想看还缺哪组测试'),(89,'已经装好机盒')]
    ix='<label>找材料、编号、测点或命令<input type="search" id="find" placeholder="例如 CN8、CALSEE、W12"></label><div class="tiles">'
    for c in cards:
        names=' · '.join(field.roles[v] for v in c['team'])
        index=' '.join([names,c['gear'],c['lead'],*c['code'],*(x for step in c['steps'] for x in step)])
        ix+=f"""<a href="#p{c['n']}" data-key="{escape(index)}"><strong>{c['n']:02}　{escape(c['title'])}</strong><small>{names}</small></a>"""
    ix+='</div>'
    blocks=[
    ('first','从实物开始','先看已经做到哪一步',select(entries)+details('谁负责哪一部分',adapted('team/TASKS.md'))+details('从制作到提交的顺序',adapted('project/EXECUTION_PLAN.md'))),
    ('index','找图或编号','全部 96 张操作图',ix),
    ('assembly','接线','需要时才展开已经做过的工艺',buttons(pick('prep'),a('../hardware/drawings/tables.html','查引脚和跳线'),a(atlas,'转动器材'))+group(3,5,6,7,8,9,11,12,13,14,15,16,18,22,32,33,34,35,36)+details('按实购物料核对',adapted('hardware/FINAL_BOM.md'))+details('接头与固件对应关系',adapted('project/INTERFACE_CONTROL.md'))),
    ('flash','程序','比对同一块板上的同一个文件',group(37,38,39,40,41,42,43,44,45,47)+note('第 41、42 页选一种方法。已经比对相同就直接查第 43 页。')+adapted('firmware/README.md')),
    ('bringup','联调','分开供电，最后才接信号针',group(48,51,52,53,54,55,56,57,58,59,60,61,64)+adapted('experiments/BENCH_SESSIONS.md')),
    ('bench','校准与测量','每个测试都有自己的读数',group(65,66,67,68,69,70,71,85,86,91,92,93)+adapted('experiments/EXPERIMENT_ROADMAP.md')),
    ('code','原理与源码','顺着实物找程序',buttons(pick('wire'),op(46),op(63))+details('输入电路和参数',adapted('hardware/TECHNICAL_REVIEW.md'))+adapted('docs/CODE_GUIDE.md')),
    ('tools','电脑复算','先确认两边看的是同一批数字',group(62,63,64)+adapted('software/README.md')+details('怎样保留原始输入与照片',adapted('test_data/README.md'))),
    ('finish','装盒与提交','核对实际送测的机器',group(87,88,89,90,91,92,93,94,95,96)+note('检查装盒后线路是否受力、两路是否仍正常、独立供电能否启动。最终条件下已有有效结果就直接查原件。')+buttons(a('../reference/NAVIGATION.md','官方材料目录'),a('../test_data/records.csv','原始空表')))]
    extra=[]
    for c in cards:
        n=c['n'];tag=f'p{n}'
        special={8:[7,9,11],14:[15,37],38:[39,40,43],40:[41,42,43],41:[43,47],42:[43,47],48:[15,51,55],59:[56,60],63:[64,65],73:[81,74],81:[74,82],90:[85,91,92],96:[1,2]}
        targets=special.get(n,[c['next']])
        parts=buttons(*(op(i) for i in targets)) if n in special else buttons(op(targets[0],'接着看　'+cards[targets[0]-1]['title'],'main'))
        img=image('../manual_src/'+c['figure'],c['title'])
        steps='<ol>'+''.join(f'<li><b>{escape(k)}</b><span>{escape(v)}</span></li>' for k,v in c['steps'])+'</ol>'
        src='<pre>'+escape('\n'.join(c['code']))+'</pre>' if c['code'] else ''
        content=(note('手边需要　'+c['gear'])+'<p>'+escape(c['lead'])+'</p><div class="pair"><div>'+img+details('为什么这样做',escape(c['why']))+'</div><div>'+steps+src+'</div></div>'+note(c['fix'],'warn')+(note(c['check']) if c['check'] else '')+parts+buttons(op(n-1,'上一张图') if n>1 else '',a('#index','按编号查图'),a('#first','按实物找下一步'),a(atlas+'#'+c['ids'][0],'看器件方向') if c['ids'] else ''))
        extra.append((tag,'',f"{n:02}　"+c['title'],content))
    footer=buttons(a('../hardware/ASSEMBLY.html','硬件详细图'),a('../reference/NAVIGATION.md','官方资料'),a('../test_data/records.csv','空记录表'),a(atlas,'立体图鉴'))
    return markup('整机图文项目书','从手里的部件继续。每张操作图的编号与手册页码相同。',blocks,footer,extra)
def render(d):
    for folder,pack in [(ROOT,False),(field.PACK,True)]:
        field.put(folder/'docs/PROJECT_GUIDE.html',guide(d,pack))
        field.put(folder/'hardware/ASSEMBLY.html',assembly(d,pack))
if __name__=='__main__':render(field.generate())
