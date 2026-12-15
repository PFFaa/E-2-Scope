"""Rebuild the operation kit with its exact reference file. No board/device operations."""
from field import M,ROOT,PACK,read,generate,roles,groups,nodes
from pathlib import Path
import json, hashlib, zipfile,sys,subprocess,tempfile,shutil,os,argparse
from html import escape as esc
import pymupdf as pdf
TITLE='示波器整机操作手册.pdf'
REPO='https://github.com/PFFaa/E-2-Scope'
PRC={5:1,7:2,15:3,16:4,21:5,48:6,25:7,19:8,20:9,18:10,35:11,26:12,14:13,32:14,6:15,8:16,88:17,90:18,9:19,10:20,4:21,49:22,87:23,56:24}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(src,dst):
    if not src.is_file():raise FileNotFoundError(src)
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists() or digest(src)!=digest(dst):shutil.copyfile(src,dst)
def sync():
    keep=[PACK/'docs/PROJECT_GUIDE.html',PACK/'hardware/ASSEMBLY.html']
    for f in keep:
        if not f.is_file():raise FileNotFoundError(f)

    def take(src,rel):
        f=PACK/rel;put(src,f);keep.append(f)
    for top in ['firmware','software','hardware/drawings','reference/official','experiments/prompts']:
        for p in sorted((ROOT/top).rglob('*')):
            if not p.is_file():continue
            r=p.relative_to(ROOT)
            if any(s in ('build','__pycache__','.git','tmp','release','Release','dist','backup','logs','node_modules') for s in r.parts):continue
            if p.suffix.lower() in ('.pyc','.exe','.obj','.log','.bin','.tmp','.o','.elf','.map','.user'):continue
            if top=='hardware/drawings' and p.suffix not in ('.svg','.html','.csv','.pdf'):continue
            if top=='reference/official' and p.suffix not in ('.tex','.pdf','.cls','.sty','.md','.txt'):continue
            if p.name.startswith('.') and p.name!='.gitattributes':continue
            take(p,r)
    take(ROOT/'test_data/records.csv','test_data/records.csv')
    take(M/'PAGE_MAP.md','manual_src/PAGE_MAP.md')
    for src in (M/'field_art').glob('*.svg'):
        take(src,src.relative_to(ROOT))
    for name in ['test_data/README.md' ,'project/INTERFACE_CONTROL.md','docs/CODE_GUIDE.md','reference/NAVIGATION.md']:
        take(ROOT/name,name)
    for name in ['team/TASKS.md','project/EXECUTION_PLAN.md','experiments/BENCH_SESSIONS.md','experiments/EXPERIMENT_ROADMAP.md']:
        txt=read(ROOT/name).replace('../整机操作包/示波器整机操作手册.pdf?raw=1#page=85','../docs/PROJECT_GUIDE.html#p85').replace('../整机操作包/示波器整机操作手册.pdf?raw=1','../docs/PROJECT_GUIDE.html').replace('(PROJECT_STATUS.md)','(../docs/PROJECT_GUIDE.html#first)').replace('(../README.md)','(../docs/PROJECT_GUIDE.html)')
        from field import put as save_text
        save_text(PACK/name,txt)
        keep.append(PACK/name)
    if (ROOT/'firmware/release').is_dir():
        sys.path.insert(0,str(ROOT/'firmware'))
        import program
        program.select('release',ROOT/'firmware')
        for name in ['E2Scope.hex','release.json']:
            take(ROOT/'firmware/release'/name,'firmware/release/'+name)
    for name in ['README.md','FINAL_BOM.md','TECHNICAL_REVIEW.md']:take(ROOT/'hardware'/name,'hardware/'+name)
    for s,d in [('SOURCES.md','资料依据.md'),('操作包说明.txt','操作包说明.txt'),('terminal.cmd','打开操作终端.cmd'),('flash.cmd','写入主板.cmd'),('console.ps1','tools/console.ps1'),('offline-flash.ps1','tools/offline-flash.ps1'),('拔线与JP2演练.html','拔线与JP2演练.html')]:
        take(M/'extras'/s,d)
    for f in ['catalogue.json','catalogue.js','viewer.css','viewer.js','index.html','README.md']:
        take(M/'atlas'/f,'立体图鉴/'+f)
    for p in (PACK/'立体图鉴').rglob('*'):
        if p.is_file() and p.relative_to(PACK/'立体图鉴').parts[0] in ('models','offline') and p.suffix.lower() in ('.js','.json','.bin','.glb','.txt','.css','.wasm','.gltf','.md','.html','.svg'):keep.append(p)
    for f in ['runtime-win64.zip','runtime.sha256','openocd-win64.zip']:
        keep.append(PACK/'tools'/f)
    assert digest(PACK/'tools/runtime-win64.zip')==read(PACK/'tools/runtime.sha256').strip().lower()
    keep.append(PACK/'.gitattributes')
    keep=sorted(set(keep))
    manifest=PACK/'SHA256SUMS.txt'
    manifest.write_text(''.join(digest(f)+'  '+f.relative_to(PACK).as_posix()+'\n' for f in keep),encoding='utf-8',newline='\n')
    keep.append(manifest)
    return keep
def kit(folder):
    files=sync();fn=folder/'E2-Scope-kit.zip'
    with zipfile.ZipFile(fn,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        for f in files:
            entry=zipfile.ZipInfo('E2-Scope-kit/'+f.relative_to(PACK).as_posix(),date_time=(2026,1,1,0,0,0))
            z.writestr(entry,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(fn) as z:assert not z.testzip()
    print(len(files),'kit files. ZIP bytes',fn.stat().st_size)
    return fn
STYLE="""
@page{size:720px 1280px;margin:0}
*{box-sizing:border-box}body{margin:0;background:white;font-family:"Microsoft YaHei","Microsoft YaHei UI",sans-serif;color:#142f3c;-webkit-print-color-adjust:exact}
section{width:720px;height:1280px;position:relative;padding:28px 35px;page-break-after:always;--size:23px;--h:350px;border-top:8px solid #07665f}
section:last-child{page-break-after:auto}
header,footer,.bar{display:flex;align-items:center;justify-content:space-between}
header{font-size:18px;color:#31566a;border-bottom:1px solid #bbd4d6;padding-bottom:11px}
header b{letter-spacing:1.3px;color:#006a61;font-weight:800} header i{font-style:normal;font-variant-numeric:tabular-nums;color:#006a61;font-weight:700}
main{font-size:var(--size);line-height:1.48;overflow-wrap:anywhere}
h1{line-height:1.25;letter-spacing:-.035em;font-size:1.52em;margin:15px 0 11px;color:#112e3c}
.gear{background:#eaf4f2;border-radius:11px;padding:9px 13px;font-size:.94em}.gear b,.check b{color:#006457;margin-right:10px}
p{margin:10px 0} .lead{font-size:.97em}figure{margin:8px auto 10px;position:relative;width:max-content}figure img{display:block;height:var(--h);width:calc(var(--h) * 1.857142857);object-fit:contain}
td,th{text-align:left} article{border-top:1px solid #d8e2e4;padding:8px 0 7px 45px;position:relative;line-height:1.38}
article span{position:absolute;left:0;top:10px;color:#006960;font-size:.96em;font-weight:700;font-variant-numeric:tabular-nums}
article b{font-weight:700}article div{color:#155c53;font-size:.94em;margin-top:2px}
pre{font:600 .85em/1.46 Consolas,"Microsoft YaHei",monospace;color:#fff;background:#183e50;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:9px;margin:7px 0;padding:8px 9px}
aside,.check,.why,.entry{font-size:.92em;line-height:1.42;margin-top:9px}
aside{padding:9px 11px;background:#fff2e4;border-radius:9px;color:#70411a}
.check{border-left:5px solid #128278;padding:5px 10px;background:#eff7f5} .why{color:#496370;padding-left:2px}
footer{position:absolute;bottom:20px;left:35px;right:35px;height:53px;border-top:1px solid #aecaca;padding-top:11px;color:#185565;font-size:18px}
footer b{color:white;background:#11685e;padding:7px 13px;border-radius:8px}
.entry{display:flex;gap:10px;color:#244b59;align-items:center;border-bottom:1px solid #83a8ad;padding-bottom:3px}
.entry i{flex:1;display:block;height:30px;background:#f3f7f8}
.bloc{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.bloc span{color:#0b5e6d;padding:6px 12px;background:#edf4f6;border-radius:6px;font-size:.9em}
"""
def html(d):
    pages=[]
    for c in d['cards']:
        n=c['n'];nxt=c['next']
        def link(target,t):return f'<span data-link="{target}">{esc(t)}</span>'
        role=' · '.join(roles[k] for k in c['team'])
        s=f'<section><header><b>E² SCOPE</b><div>{groups[c["chapter"]][1]}</div><div>{role}</div><i>{n:02} / 96</i></header><main><h1>{esc(c["title"])}</h1>'
        s+='<div class=gear><b>准备</b>'+esc(c['gear'])+'</div><p class=lead>'+esc(c['lead'])+'</p>'
        s+=f'<figure><img src="{(M/c["figure"]).resolve().as_uri()}"></figure>'
        for i,(a,b) in enumerate(c['steps']):
            dest={1:[7,15,37,51],2:[5,37,51,65,87]}.get(n)
            attrs=f'data-link="{dest[i]}"' if dest and i<len(dest) else ''
            s+=f'<article {attrs}><span>{i+1:02}</span><b>{esc(a)}</b><div>{esc(b)}</div></article>'
        if c['code']:s+='<pre>'+esc('\n'.join(c['code']))+'</pre>'
        if n in [40,52,55,65,66,68,69,93]:
            values={40:['IOREF / VDDA / VREFP  (V)'],52:['V0 / U3.1 / U3.7  (V)'],55:['VDDA / VREFP / L  (V)'],65:['UID / 档位 / 位数'],66:['A · 入口伏数 / 平均数','B · 入口伏数 / 平均数'],68:['C · 实测 / 计算 / 绝对差 (V)'],69:['Rs / Ri / Vs / Vx / Rin'],93:['原始记录和附件路径']}
            for j,label in enumerate(values[n]):s+=f'<div class=entry>{label}<i data-fill="Entry{n}_{j}"></i></div>'
        if n in [91,92]:
            for j,label in enumerate(['板号和版本','照片和备注'] if n==92 else ['板号和版本','暂停和量程','切换与照片']):
                s+=f'<div class=entry>{label}<i data-fill="Note{n}_{j}"></i></div>'
        s+='<aside><b>遇到问题　</b>'+esc(c['fix'])+'</aside><div class=why>'+esc(c['why'])+'</div>'
        if c['check']:s+='<div class=check><b>再看一眼</b>'+esc(c['check'])+'</div>'
        extras={1:[(2,'按分工找页'),(7,'接屏幕'),(37,'找程序'),(51,'测小板')],2:[(7,'屏幕'),(15,'输入板'),(41,'写入'),(59,'查六组'),(85,'对题号'),(91,'记录')],8:[(9,'缺线段，先配线'),(11,'已有分线，只检查')],14:[(15,'制作输入板'),(37,'检查主板程序')],38:[(39,'需要编译'),(40,'已有文件')],40:[(41,'直接检查与写入'),(42,'用图形软件')],45:[(46,'了解程序'),(47,'排查故障')],48:[(15,'小板还没做完'),(37,'查主板')],59:[(55,'复查供电'),(57,'补宽档'),(58,'补小档')],68:[(65,'还有别的行'),(69,'校准已核对')],73:[(74,'频谱已测过')],81:[(82,'已测完其余基础')],85:[(72,'基础'),(76,'扩展'),(78,'占空比'),(81,'频谱'),(83,'相位')],96:[(-1,'打开 GitHub 项目'),(2,'回到目录')]}
        if n in extras:s+='<div class=bloc>'+''.join(link(t,label) for t,label in extras[n])+'</div>'
        note='可点图转动零件' if n in PRC else ('可填写原始值' if n in (59,91,92) else '整机操作手册')
        if n in (72,73,74,75):note=link(91,'填写基础结果')
        elif n in range(76,85):note=link(92,'填写提高结果')
        s+=f'</main><footer>{link(2,"章节目录")}{link(max(1,n-1),"上一页")}<div>{note}</div><b data-link="{nxt}">接着看 {nxt:02} →</b></footer></section>'
        pages.append(s)
    return '<!doctype html><meta charset=utf-8><style>'+STYLE+'</style>'+''.join(pages)

def annotate(doc,n,lay):
    pg=doc[n-1]
    def transform(box):
        x0,y0,x1,y1=box
        return pdf.Rect(x0*pg.rect.width/720,y0*pg.rect.height/1280,x1*pg.rect.width/720,y1*pg.rect.height/1280)
    for target,r in lay['links']:
        if target<0:pg.insert_link(dict(kind=pdf.LINK_URI,uri=REPO,**{'from':transform(r)}))
        elif target!=n:pg.insert_link(dict(kind=pdf.LINK_GOTO,page=target-1,to=pdf.Point(0,0),**{'from':transform(r)}))
    x0,y0,x1,y1=lay['fig'];dx=(x1-x0)/650;dy=(y1-y0)/350
    fields=lay['fields'][:]
    if n in (59,91,92):
        head,bot,rows,widths={59:(50,302,3,[226,99,99,99,99]),91:(50,302,4,[51,190,190,191]),92:(47,308,12,[64,182,182,194])}[n]
        rh=(bot-head)/(rows+1)
        for row in range(rows):
            for col in range(1,len(widths)):
                x=14+sum(widths[:col]);y=head+rh*(row+1)
                fields.append((f'Page{n}_{row+1}_{col}',[x0+dx*(x+2),y0+dy*(y+1),x0+dx*(x+widths[col]-2),y0+dy*(y+rh-3)]))
    for name,r in fields:
        rect=transform(r)
        w=pdf.Widget();w.field_name=name;w.field_type=pdf.PDF_WIDGET_TYPE_TEXT
        w.rect=rect;w.text_font='Helv';w.text_fontsize=min(12,rect.height*.71)
        w.text_color=(.02,.25,.33);w.border_color=(.64,.76,.82);w.border_width=.45
        pg.add_widget(w)
    if n not in PRC:return
    group=PRC[n];folder=M/'atlas/prc'
    def obj(data):
        x=doc.get_new_xref();doc.update_object(x,data);return x
    views=[obj(v) for v in json.loads(read(folder/'views.json'))[str(group)]]
    prc=obj('<< /Type /3D /Subtype /PRC /DV 0 /VA ['+' '.join(str(v)+' 0 R' for v in views)+'] >>')
    data=(folder/f'{group}.prc').read_bytes();assert data[:3]==b'PRC'
    doc.update_stream(prc,data)
    r=transform(lay['fig'])
    left,top,right,bottom=r.x0,pg.rect.height-r.y0,r.x1,pg.rect.height-r.y1
    poster=obj(f'<< /Type /XObject /Subtype /Form /BBox [0 0 {r.width} {r.height}] /Resources << >> >>')
    doc.update_stream(poster,b'q Q')
    x=obj(f'<< /Type /Annot /Subtype /3D /P {pg.xref} 0 R /Rect [{left} {bottom} {right} {top}] /F 0 /AP << /N {poster} 0 R >> /3DD {prc} 0 R /3DV {views[0]} 0 R /3DI true /3DA << /A /XA /AIS /L /D /PI /DIS /U /TB true >> /Contents (Drag to rotate parts) >>')
    typ,arr=doc.xref_get_key(pg.xref,'Annots')
    if typ=='xref':
        y=int(arr.split()[0]);doc.update_object(y,doc.xref_object(y).strip()[:-1]+f' {x} 0 R ]')
    else:doc.xref_set_key(pg.xref,'Annots',(arr[:-1] if typ=='array' else '[')+f' {x} 0 R ]')
def build(d,folder,output):
    sys.path.insert(0,str(ROOT/'docs'))
    import build_guide
    build_guide.render(d)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'field.html').write_text(html(d),encoding='utf-8')
    subprocess.run(['node',str(M/'print_field.cjs'),str(folder)],check=True,timeout=150)
    layout=json.loads(read(folder/'layout.json'))
    doc=pdf.open(folder/'field-base.pdf')
    assert len(layout)==len(doc)==96,(len(layout),len(doc))
    doc.set_metadata({'title':'E²-Scope · 示波器整机操作手册','author':'E-2-Scope','subject':'装配、程序、测量与交付'})
    toc=[]
    for n,c in enumerate(d['cards'],1):
        if n in dict(groups):toc.append([1,dict(groups)[n],n])
        toc.append([2,f'{n:02}   '+c['title'],n])
        annotate(doc,n,layout[n-1])
    for role,who in roles.items():
        items=[c for c in d['cards'] if role in c['team']]
        toc.append([1,who+' · 分工索引',items[0]['n']])
        for c in items:toc.append([2,str(c['n'])+'  '+c['title'],c['n']])
    doc.set_toc(toc,collapse=1)
    doc.xref_set_key(doc.pdf_catalog(),'Extensions','<< /ADBE << /BaseVersion /1.7 /ExtensionLevel 3 >> >>')
    for f in [kit(folder),PACK/'firmware/images/e2scope.hex']:
        doc.embfile_add(f.name,f.read_bytes(),filename=f.name,ufilename=f.name,desc=f.name)
    tmp=folder/'field-final.pdf'
    doc.save(tmp,garbage=4,deflate=True);doc.close()
    with pdf.open(tmp) as result:
        assert sum(k==26 for pg in result for x,k,_ in pg.annot_xrefs())==24
        assert len(result.embfile_names())==2
        assert sum(1 for pg in result for w in pg.widgets())==74
        for i,pg in enumerate(result):
            assert len(pg.get_text())>100,i
            assert len(pg.get_links())>=2,i
            assert all(0<=k['page']<len(result) for k in pg.get_links() if k['kind']==pdf.LINK_GOTO)
        print('PASS',len(result),'pages, annotations, internal links and 3D. Bytes',tmp.stat().st_size)
    if tmp.resolve()!=output.resolve():put(tmp,output)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--work',type=Path)
    parser.add_argument('--output',type=Path,default=PACK/TITLE)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:build(generate(),args.work or Path(tmp),args.output)
if __name__=='__main__':main()
