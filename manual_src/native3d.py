"""Convert the shipped GLB triangles to PRC and add click-activated PDF annotations.

mesh.exe is the build-time triangle writer, linked with Asymptote's oPRCFile.
The page retains its ordinary vector/poster art when annotation support is absent.
"""
import math,json,struct,subprocess,sys
from pathlib import Path
import numpy as np
import pymupdf as pdf
def glb(path):
    b=path.read_bytes();assert b[:4]==b'glTF' and struct.unpack_from('<I',b,4)[0]==2
    pos=12
    while pos<len(b):
        length,kind=struct.unpack_from('<I4s',b,pos); data=b[pos+8:pos+8+length];pos+=8+length
        if kind==b'JSON':g=json.loads(data)
        elif kind==b'BIN\0':buf=data
    def array(i):
        a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
        typ={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        cols={'VEC3':3,'SCALAR':1}[a['type']];size=np.dtype(typ).itemsize
        return np.ndarray((a['count'],cols),dtype=typ,buffer=buf,offset=view.get('byteOffset',0)+a.get('byteOffset',0),strides=(view.get('byteStride',size*cols),size)).copy()
    out=[]
    def walk(i,parent):
        n=g['nodes'][i]
        if 'matrix' in n:M=np.asarray(n['matrix']).reshape(4,4).T
        else:
            x,y,z,w=n.get('rotation',[0,0,0,1])
            r=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
            M=np.eye(4);M[:3,:3]=r@np.diag(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0])
        M=parent@M
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                assert p.get('mode',4)==4
                v=array(p['attributes']['POSITION']);v=v@M[:3,:3].T+M[:3,3]
                f=array(p['indices']).reshape(-1,3) if 'indices' in p else np.arange(len(v)).reshape(-1,3)
                mat=g.get('materials',[{}])[p.get('material',0)].get('pbrMetallicRoughness',{}).get('baseColorFactor',[.55,.6,.6,1])
                out.append((v,f,mat))
        for j in n.get('children',[]):walk(j,M)
    for i in g['scenes'][g.get('scene',0)]['nodes']:walk(i,np.eye(4))
    assert out
    return out
def panel(parts,catalog,work,exe,models):
    work.mkdir(parents=True,exist_ok=True)
    cols=min(3,len(parts));rows=math.ceil(len(parts)/cols)
    centers={}; mesh=work/'panel.mesh';result=work/'panel.prc'
    ay=math.radians(-25);ax=math.radians(28)
    rot=np.array([[1,0,0],[0,math.cos(ax),-math.sin(ax)],[0,math.sin(ax),math.cos(ax)]])@np.array([[math.cos(ay),0,math.sin(ay)],[0,1,0],[-math.sin(ay),0,math.cos(ay)]])
    with mesh.open('w',encoding='ascii') as fh:
        for j,key in enumerate(parts):
            group=glb(models/(key+'.glb'));vs=np.concatenate([a[0] for a in group])@rot.T
            middle=(vs.max(axis=0)+vs.min(axis=0))*.5
            scale=1.55/max(float(np.ptp(vs,axis=0).max()),1e-10)
            center=(2.05*(j%cols-(cols-1)/2),1.9*((rows-1)/2-j//cols),0)
            centers[key]=center
            for n,(vertices,faces,color) in enumerate(group):
                verts=((vertices@rot.T)-middle)*scale+center
                print(key+'_'+str(n),len(verts),len(faces),*color[:3],file=fh)
                np.savetxt(fh,verts,'%.7g');np.savetxt(fh,faces,'%d')
    subprocess.run([str(exe),mesh.name,result.name],cwd=work,check=True,capture_output=True)
    out=result.read_bytes();assert out[:3]==b'PRC' and len(out)>300
    return out,centers,max(6,rows*4.1,cols*2.3)
def add_native(doc,items,layout,models,exe,cache):
    def obj(s):
        x=doc.get_new_xref();doc.update_object(x,s);return x
    doc.xref_set_key(doc.pdf_catalog(),'Extensions','<< /ADBE << /BaseVersion /1.7 /ExtensionLevel 3 >> >>')
    def view(name,c,dist):
        x,y,z=c;ps=pdf.get_pdf_str(name)
        return obj(f'<< /Type /3DView /XN {ps} /IN {ps} /MS /M /CO {dist} /C2W [1 0 0 0 -1 0 0 0 -1 {x} {y} {dist+z}] /P << /Subtype /P /PS /Min /FOV 35 >> /LS << /Subtype /CAD >> /BG << /Subtype /SC /CS /DeviceRGB /C [0.96 0.98 0.97] >> >>')
    count=0;grouped={}
    for i,p in enumerate(items):
        keys=p['parts']
        if not keys:continue
        keys=list(dict.fromkeys(keys)); cachekey=tuple(keys)
        if cachekey not in grouped:
            data,centers,dist=panel(keys,{},cache/('p'+str(i+1)),exe,models)
            default=view('全部零件',(0,0,0),dist)
            views=[default]+[view(k,centers[k],3.7) for k in keys]
            st=obj('<< /Type /3D /Subtype /PRC /DV 0 /VA ['+' '.join(f'{v} 0 R' for v in views)+'] >>')
            doc.update_stream(st,data,compress=False); grouped[cachekey]=(st,default)
        st,default=grouped[cachekey]
        pg=doc[i];L=layout[i];width,height=pg.rect.width,pg.rect.height
        x0=L['x']/L['pw']*width;x1=(L['x']+L['w'])/L['pw']*width
        y1=height-L['y']/L['ph']*height;y0=height-(L['y']+L['h'])/L['ph']*height
        poster=obj(f'<< /Type /XObject /Subtype /Form /BBox [0 0 {x1-x0:.3f} {y1-y0:.3f}] /Resources << >> >>');doc.update_stream(poster,b'q Q')
        ann=obj(f'<< /Type /Annot /Subtype /3D /P {pg.xref} 0 R /Rect [{x0:.3f} {y0:.3f} {x1:.3f} {y1:.3f}] /F 0 /AP << /N {poster} 0 R >> /3DD {st} 0 R /3DV {default} 0 R /3DI true /3DA << /A /XA /AIS /L /D /PI /DIS /U /TB true >> /Contents (Drag to rotate parts) >>')
        typ,arr=doc.xref_get_key(pg.xref,'Annots')
        if typ=='xref':ax=int(arr.split()[0]);old=doc.xref_object(ax).strip();doc.update_object(ax,old[:-1]+f' {ann} 0 R ]')
        else:doc.xref_set_key(pg.xref,'Annots',(arr[:-1] if typ=='array' else '[')+f' {ann} 0 R ]')
        count+=1
    return count
