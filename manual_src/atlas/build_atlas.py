"""Rebuild self-contained GLBs, offline browser payloads and A4 manuscript plates."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from math import ceil,cos,sin,pi
from html import escape
from collections import defaultdict
import struct,json,base64
from raster import embedded_mesh
from parts import ITEMS,SOURCES
from pages import PAGES
from models import make,sub,cross,dot,mul,unit
ROOT=Path(__file__).resolve().parent
MODELS=ROOT/"models"
WIDGET=ROOT/"offline"
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def rgb(c):return [int(c[k:k+2],16)/255 for k in (1,3,5)]
def gl_vec(p):return(p[0],p[2],-p[1])
def make_glb(scene,item):
    shapes=defaultdict(list)
    for pts,c in scene.faces:shapes[c].append(pts)
    binary=bytearray();mat=[];views=[];acc=[];prim=[]
    def accessor(rows,typ,ct,fmt,target,limits=False):
        while len(binary)%4:binary.append(0)
        off=len(binary)
        for row in rows:binary.extend(struct.pack("<"+fmt,*row))
        index=len(views);views.append(dict(buffer=0,byteOffset=off,byteLength=len(binary)-off,target=target))
        meta=dict(bufferView=index,count=len(rows),type=typ,componentType=ct)
        if limits:meta.update(min=list(map(min,zip(*rows))),max=list(map(max,zip(*rows))))
        acc.append(meta);return len(acc)-1
    for color,faces in shapes.items():
        positions=[];normals=[];indices=[];seen={}
        for f in faces:
            f0=f[0];normal=unit(cross(sub(f[1],f0),sub(f[2],f0)))
            if dot(normal,normal)<.1:continue
            normal=tuple(round(x,6) for x in gl_vec(normal))
            ids=[]
            for p in f:
                q=tuple(round(x*.001,8) for x in gl_vec(p))
                key=(q,normal)
                if key not in seen:seen[key]=len(positions);positions.append(q);normals.append(normal)
                ids.append(seen[key])
            for j in range(1,len(ids)-1):indices.extend([(ids[0],),(ids[j],),(ids[j+1],)])
        if not indices:continue
        linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb(color)]
        mat.append(dict(name=color,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=linear+[1],metallicFactor=.05,roughnessFactor=.72)))
        prim.append(dict(attributes=dict(POSITION=accessor(positions,"VEC3",5126,"fff",34962,True),NORMAL=accessor(normals,"VEC3",5126,"fff",34962)),indices=accessor(indices,"SCALAR",5123,"H",34963),material=len(mat)-1,mode=4))
    g=dict(asset=dict(version="2.0",generator="E-2-Scope hardware atlas"),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=item["id"])],
      meshes=[dict(name=item["title"],primitives=prim)],materials=mat,buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=acc,
      extras=dict(part=item["id"],spec=item["spec"],source=SOURCES[item["source"]][0],accuracy="教学近似模型；不可用于取尺寸/加工",hotspots=[dict(label=t["text"],position=mul(gl_vec(t["point"]),.001)) for t in scene.tags]))
    encoded=compact(g).encode("utf8");encoded+=b" "*(-len(encoded)%4);binary+=b"\0"*(-len(binary)%4)
    return struct.pack("<4sII",b'glTF',2,28+len(encoded)+len(binary))+struct.pack("<I4s",len(encoded),b'JSON')+encoded+struct.pack("<I4s",len(binary),b'BIN\0')+binary
def camera(key):
    if key in ("screw","nut","standoff"):return (0,.95 if key=="nut" else .65)
    if key=="screen":return (pi,-1.48)
    if key=="nucleo":return(-.08,1.31)
    if key=="proto":return(-.30,.99)
    if key in ("bas","opa","sop","sot"):return(-.12,1.21)
    if key=="dpdt":return(-.54,-.51)
    if key in ("meter","tweezer","tie","caliper"):return(-.13,1.16)
    return(-.48,.59)
def axes(yaw,pitch):
    return ((cos(yaw),sin(yaw),0),(-sin(yaw)*sin(pitch),cos(yaw)*sin(pitch),cos(pitch)),(sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
def render(scene,angle,rect,markers=(),captions=()):
    R,U,D=axes(*angle)
    x,y,w,h=rect;points=[p for f,_ in scene.faces for p in f]
    X=[dot(p,R) for p in points];Y=[dot(p,U) for p in points]
    midx=(max(X)+min(X))/2;midy=(max(Y)+min(Y))/2
    scale=min(w/max(1,max(X)-min(X)),h/max(1,max(Y)-min(Y)))
    def xy(p):return (x+w*.5+(dot(p,R)-midx)*scale,y+h*.5-(dot(p,U)-midy)*scale)
    light=unit((-.4,-.6,.85));visible=[]
    for f,c in scene.faces:
        n=unit(cross(sub(f[1],f[0]),sub(f[2],f[0])))
        if dot(n,D)<=.002:continue
        intensity=.65+.29*max(0,dot(n,light))+.10*max(0,dot(n,D))
        color=bytes(min(255,round(v*intensity*255)) for v in rgb(c))
        visible.append((f,color))
    chunks=[embedded_mesh(visible,rect,xy,lambda point:dot(point,D))]
    for i,tag in markers:
        px,py=xy(tag["point"]);chunks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="9.6" fill="#093e47" stroke="white" stroke-width="1.7"/><text x="{px:.1f}" y="{py+4:.1f}" text-anchor="middle" fill="white" font-size="12" font-weight="700">{i}</text>')
    for name,point in captions:
        px,_=xy(point)
        chunks.append(f'<text x="{px:.1f}" y="{y+h+15:.1f}" text-anchor="middle" fill="#17454a" font-weight="700" font-size="13">{escape(name)}</text>')
    return "".join(chunks)
def clip(s,n):
    result="";width=0
    for c in s:
        amount=1.0 if ord(c)>255 else .54
        if width+amount>n:return result+"…"
        result+=c;width+=amount
    return result
def text(x,y,s,size=16,fill="#143d43",weight=550):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(s)}</text>'
def plate(page,scenes):
    keys=page["parts"];n=len(keys)
    chunks=['<svg xmlns="http://www.w3.org/2000/svg" width="650" height="350" viewBox="0 0 650 350" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif"><rect width="650" height="350" fill="#f3f6f0"/>']
    chunks.append(text(14,21,"器件识别  /  教学网格投影",14,"#3e605f",650));chunks.append(text(445,21,"外形示意  ·  数值读包签",13,"#44605d"))
    if n==1:
        key=keys[0];obj=scenes[key];it=ITEMS[key];chosen=list(enumerate(obj.tags[:4],1))
        chunks.append('<rect x="9" y="32" width="394" height="304" rx="8" fill="white"/>')
        front_markers=[(i,tag) for i,tag in chosen if key!="proto" or tag["side"]!="bottom"]
        chunks.append(render(obj,camera(key),(22,49,367,268),front_markers))
        chunks.append(text(416,62,it["title"],19));chunks.append(text(416,86,clip(it["spec"],22),14,"#526860"))
        for i,tag in chosen:chunks.append(text(416,108+32*i,str(i)+"  "+clip(tag["text"],16),14))
        if key=="proto":chunks.append(render(obj,(pi,-1.15),(442,243,145,66),[(i,t) for i,t in chosen if t["side"]=="bottom"]));chunks.append(text(449,326,"背面 · 整片地铜",13))
        else:chunks.append(text(416,310,"真实编号以实物标记为准",13,"#526860"))
    else:
        cols=2 if n<=4 else 3;rows=ceil(n/cols);cw=(634-(cols-1)*6)/cols;ch=(303-(rows-1)*5)/rows
        for i,key in enumerate(keys):
            it=ITEMS[key];x=8+(i%cols)*(cw+6);y=31+(i//cols)*(ch+5)
            chunks.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="7" fill="white"/>')
            title=it["title"];chunks.append(text(x+8,y+20,clip(title,cw/17-1),16))
            cue=it["spec"]
            if it["group"] in ("分值电阻","分值电容"):cue="包签 "+it["spec"]
            chunks.append(text(x+8,y+37,clip(cue,cw/12-2),12,"#4c635e"))
            if key=="screen" and page["art"]=="plate-02.svg":
                chunks.append(render(scenes[key],camera(key),(x+12,y+49,cw-24,135)))
                chunks.append(text(x+12,y+205,"J2 插座 · 背面印字朝正",14))
                for j,pin_name in enumerate(("VCC","GND","DIN","CLK","CS","DC","RST","BL")):
                    col,row=divmod(j,4);chunks.append(text(x+13+col*132,y+228+row*18,f"{j+1}   {pin_name}",13))
            elif key in ("screw","nut","standoff"):
                labels=[(tag["text"].split(" · ")[0],tag["point"]) for tag in scenes[key].tags]
                chunks.append(render(scenes[key],camera(key),(x+12,y+44,cw-24,ch-73),captions=labels))
            else:chunks.append(render(scenes[key],camera(key),(x+12,y+43,cw-24,ch-51)))
    chunks.append('</svg>');return "".join(chunks)
def main():
    MODELS.mkdir(exist_ok=True);WIDGET.mkdir(exist_ok=True)
    scenes={};catalog=[]
    for key,item in ITEMS.items():
        s=make(item);scenes[key]=s;mesh=make_glb(s,item)
        (MODELS/(key+".glb")).write_bytes(mesh)
        (WIDGET/(key+".js")).write_text('window.atlasModel('+compact(key)+','+compact(base64.b64encode(mesh).decode('ascii'))+');\n',encoding="utf8")
        catalog.append(dict(**item,hotspots=s.tags,view=camera(key),reference=SOURCES[item["source"]]))
    assert set(ITEMS)=={k for p in PAGES for k in p["parts"]},set(ITEMS)-{k for p in PAGES for k in p["parts"]}
    assert [i for i,p in enumerate(PAGES,1) if p["gate"]]==[6,12,18,24]
    for p in PAGES:(ROOT/p["art"]).write_text(plate(p,scenes),encoding="utf8")
    (ROOT/"pages.json").write_text(json.dumps(PAGES,ensure_ascii=False,indent=2),encoding="utf8")
    (ROOT/"catalogue.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding="utf8")
    (ROOT/"catalogue.js").write_text('window.ATLAS='+compact(catalog)+';\n',encoding="utf8")
    print(len(catalog),"distinct meshes,",len(PAGES),"plates,",sum(x.stat().st_size for x in MODELS.glob("*.glb")),"GLB bytes")
if __name__=="__main__":main()

