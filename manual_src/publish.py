"""Build kit tree and PDF with native PRC objects and a full extractable ZIP."""
# Archived generator, retained for page-to-page comparison.
if __name__=="__main__":
    raise SystemExit("历史版只供查阅。当前手册入口为 E-2-Scope/manual_src/field_pdf.py。")

import argparse,hashlib,json,shutil,sys,zipfile
from pathlib import Path
import pymupdf as pdf
from native3d import add_native
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
TITLE="示波器整机操作手册.pdf"
def copytree(src,dst,include):
    for f in sorted(src.rglob('*')):
        rel=f.relative_to(src)
        if f.is_file() and include(f,rel):
            target=dst/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def kit_files(work, dest):
    basic=lambda f,r:all(k not in ('__pycache__','build','.git','tmp') for k in r.parts) and f.suffix not in ('.pyc','.obj')
    for d in ['firmware','software']:
        copytree(REPO/d,dest/d,lambda f,r:basic(f,r) and (f.suffix.lower()!='.md' or 'vendor' in r.parts))
    for d in ['experiments/prompts']:
        copytree(REPO/d,dest/d,basic)
    copy(REPO/'test_data/records.csv',dest/'test_data/records.csv')
    for f in ['pins.csv','jumpers.csv','pads-top.svg','pads-bottom.svg','wires-top.svg','common.svg','channel-1.svg','channel-2.svg','enclosure.svg','tables.html']:
        copy(REPO/'hardware/drawings'/f,dest/'hardware/drawings'/f)
    for f in REPO.glob('reference/official/**/*.tex'):copy(f,dest/f.relative_to(REPO))
    rt=work/'runtime-win64.zip'
    copy(rt,dest/'tools/runtime-win64.zip')
    copy(work/'openocd-win64.zip',dest/'tools/openocd-win64.zip')
    copy(ROOT/'extras/offline-flash.ps1',dest/'tools/offline-flash.ps1')
    (dest/'tools/runtime.sha256').write_text(digest(rt),encoding='ascii')
    for sf,tf in [('terminal.cmd','打开操作终端.cmd'),('flash.cmd','写入主板.cmd'),('console.ps1','tools/console.ps1')]:
        copy(ROOT/'extras'/sf,dest/tf)
    copy(ROOT/'extras/拔线与JP2演练.html',dest/'拔线与JP2演练.html')
    atlas=ROOT/'atlas'
    # Include the offline viewer, the glTF catalogue and all independent meshes.
    # Additional sources used solely to draw PDF artwork are kept in the author tree.
    def atlas_runtime(f,r):
        if any(k in ('__pycache__','renders','screens','qa','sources','__qa') for k in r.parts):return False
        if f.name in ('pages.json',) or f.suffix.lower() in ('.py','.pdf','.ps1','.cmd','.pyc'):return False
        if f.suffix.lower()=='.svg' and f.name in {Path(x['art']).name for x in atlas_pages}:return False
        return True
    atlas_pages=json.loads((atlas/'pages.json').read_text(encoding='utf8'))
    copytree(atlas,dest/'立体图鉴',atlas_runtime)
    assert (dest/'立体图鉴/index.html').is_file()
    if (ROOT/'extras/SOURCES.md').exists():copy(ROOT/'extras/SOURCES.md',dest/'资料依据.md')
    if (ROOT/'extras/操作包说明.txt').exists():copy(ROOT/'extras/操作包说明.txt',dest/'操作包说明.txt')
    files=sorted(f for f in dest.rglob('*') if f.is_file() and f.name not in ('SHA256SUMS.txt',TITLE) and f.relative_to(dest).parts[:2]!=('tools','runtime'))
    (dest/'SHA256SUMS.txt').write_text(''.join(digest(f)+'  '+f.relative_to(dest).as_posix()+'\n' for f in files),encoding='utf8')
    return files+[dest/'SHA256SUMS.txt']
def run(work,dest,exe):
    dest.mkdir(exist_ok=True,parents=True)
    files=kit_files(work,dest)
    render=work/'render'; index=json.loads((render/'index.json').read_text(encoding='utf8'));sects=json.loads((render/'sections.json').read_text(encoding='utf8')); layout=json.loads((render/'layout.json').read_text(encoding='utf8'))
    assert len(index)>=40 and len(index)==len(layout);checks=[r['page'] for r in index if r['gate']]
    assert all(5<=b-a<=7 for a,b in zip([0]+checks,checks)) and len(index)-checks[-1]<=6
    assert all(sum(k in p['role'] for p in index)>=20 for k in "ABC")
    archive=work/'E2-Scope-kit.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in files:z.write(f,f.relative_to(dest).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix.lower()=='.zip' else zipfile.ZIP_DEFLATED)
    doc=pdf.open(render/'raw.pdf');assert len(doc)==len(index)
    marks=[]
    for s,a,b in sects:
        marks.append([1,s,a])
        for row in index[a-1:b]:
            marks.append([2,row['title'],row['page']])
    doc.set_toc(marks);doc.set_metadata(dict(title="示波器整机操作手册",author="E-2-Scope 项目组（Codex 辅助编写手册）",subject="装配、烧录、校准与实验操作。程序与图纸来源见随附的《资料依据》。"))
    doc.embfile_add('E2-Scope-kit.zip',archive.read_bytes(),filename='E2-Scope-kit.zip',desc='Offline firmware, software, models and lab materials')
    doc.embfile_add('e2scope.hex',(dest/'firmware/images/e2scope.hex').read_bytes(),filename='e2scope.hex',desc='NUCLEO-H753ZI firmware image')
    count=add_native(doc,index,layout,dest/'立体图鉴/models',exe,work/'prc')
    assert count>0
    doc.xref_set_key(doc.pdf_catalog(),'Version','/1.7')
    out=dest/TITLE; doc.save(out,garbage=4,deflate=True);doc.close()
    again=pdf.open(out);assert len(again)==len(index) and hashlib.sha256(again.embfile_get('E2-Scope-kit.zip')).hexdigest()==digest(archive)
    print(len(index),'pages;',count,'native 3D panels;',len(files),'execution files;',round(out.stat().st_size/1024/1024,1),'MiB')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('dest',type=Path);p.add_argument('converter',type=Path)
    a=p.parse_args();run(a.work.resolve(),a.dest.resolve(),a.converter.resolve())
