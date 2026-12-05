"use strict";
(() => {
  const byId = (id) => document.getElementById(id);
  const catalogue = window.ATLAS;
  const byKey = new Map(catalogue.map((p) => [p.id, p]));
  const stage = byId("stage"), canvas = byId("mesh"), ctx = canvas.getContext("2d");
  const cache = new Map(), loading = new Set(), pointers = new Map();
  let selected, model, yaw, pitch, zoom = 1, focus = -1, labels = true, frame = 0;
  let activePins = [], featureButtons = [], lastTouch = 0;
  const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  function parseGLB(encoded) {
    const bytes = Uint8Array.from(atob(encoded), (c)=>c.charCodeAt(0));
    const view = new DataView(bytes.buffer);
    if (view.getUint32(0,true)!==0x46546c67 || view.getUint32(4,true)!==2) throw Error("GLB 头无法识别");
    const jsonSize = view.getUint32(12,true);
    const gltf = JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+jsonSize)));
    const binStart = 28+jsonSize;
    function values(index) {
      const a=gltf.accessors[index], v=gltf.bufferViews[a.bufferView];
      const start=binStart+(v.byteOffset||0)+(a.byteOffset||0);
      if(a.componentType===5126)return new Float32Array(bytes.buffer,start,a.count*3);
      if(a.componentType===5123)return new Uint16Array(bytes.buffer,start,a.count);
      if(a.componentType===5125)return new Uint32Array(bytes.buffer,start,a.count);
      throw Error("未知网格索引格式");
    }
    const verts=[], faces=[], mins=[Infinity,Infinity,Infinity],maxs=[-Infinity,-Infinity,-Infinity];
    for(const p of gltf.meshes[0].primitives) {
      const positions=values(p.attributes.POSITION), normals=values(p.attributes.NORMAL), ids=values(p.indices);
      const offset=verts.length, hex=gltf.materials[p.material].name.slice(1);
      const color=[0,2,4].map((i)=>parseInt(hex.slice(i,i+2),16));
      for(let i=0;i<positions.length;i+=3){
        const point=[positions[i]*1000,-positions[i+2]*1000,positions[i+1]*1000];
        verts.push(point);
        for(let j=0;j<3;j++){mins[j]=Math.min(mins[j],point[j]); maxs[j]=Math.max(maxs[j],point[j]);}
      }
      for(let i=0;i<ids.length;i+=3) {
        const n=ids[i]*3;
        faces.push({a:offset+ids[i], b:offset+ids[i+1], c:offset+ids[i+2],
          n:[normals[n],-normals[n+2],normals[n+1]],color});
      }
    }
    const center=mins.map((v,i)=>(v+maxs[i])/2);
    let radius=0;
    for(const p of verts)radius=Math.max(radius,Math.hypot(...p.map((x,i)=>x-center[i])));
    return {verts, faces, center, radius};
  }
  function schedule(){if(!frame)frame=requestAnimationFrame(draw);}
  function draw(){
    frame=0;
    const w=stage.clientWidth,h=stage.clientHeight, dpr=Math.min(window.devicePixelRatio||1,2);
    if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr); canvas.height=Math.round(h*dpr);}
    ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle="#e9efe5";ctx.fillRect(0,0,w,h);
    if(!model)return;
    const sy=Math.sin(yaw),cy=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
    const right=[cy,sy,0], up=[-sy*sp,cy*sp,cp], toward=[sy*cp,-cy*cp,sp];
    const scale=Math.min(w,h)*.435/model.radius*zoom;
    const rc=dot(model.center,right),uc=dot(model.center,up),dc=dot(model.center,toward);
    const proj=(p)=>[w/2+(dot(p,right)-rc)*scale,h/2-(dot(p,up)-uc)*scale,dot(p,toward)-dc];
    // Depth per pixel keeps a large PCB face behind components at both ends.
    const vertices=model.verts.map((p)=>{const q=proj(p);return [q[0]*dpr,q[1]*dpr,q[2]];});
    const width=canvas.width,height=canvas.height;
    const pixels=ctx.createImageData(width,height), rgba=pixels.data;
    const colors=new Uint32Array(rgba.buffer),depth=new Float32Array(width*height);
    colors.fill(0xffe5efe9);depth.fill(-Infinity);
    for(const f of model.faces){
      const facing=dot(f.n,toward);if(facing<=.002)continue;
      const a=vertices[f.a],b=vertices[f.b],c=vertices[f.c];
      const bx=b[0]-a[0],by=b[1]-a[1],cx=c[0]-a[0],cy=c[1]-a[1],det=bx*cy-by*cx;
      if(Math.abs(det)<1e-8)continue;
      const x0=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0]))),x1=Math.min(width-1,Math.ceil(Math.max(a[0],b[0],c[0])));
      const y0=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1]))),y1=Math.min(height-1,Math.ceil(Math.max(a[1],b[1],c[1])));
      const du=cy/det,dv=-by/det,dz1=b[2]-a[2],dz2=c[2]-a[2];
      const shade=.65+.29*Math.max(0,dot(f.n,[-.369,-.553,.784]))+.10*facing;
      const rgb=f.color.map(v=>Math.min(255,Math.round(v*shade)));
      const color=(255<<24)|(rgb[2]<<16)|(rgb[1]<<8)|rgb[0];
      for(let y=y0;y<=y1;y++){
        const dy=y+.5-a[1],dx=x0+.5-a[0];
        let u=(dx*cy-dy*cx)/det,v=(bx*dy-by*dx)/det,idx=y*width+x0;
        for(let x=x0;x<=x1;x++,idx++,u+=du,v+=dv){
          if(u<-.000001||v<-.000001||u+v>1.000001)continue;
          const z=a[2]+u*dz1+v*dz2;
          if(z>=depth[idx]){depth[idx]=z;colors[idx]=color;}
        }
      }
    }
    ctx.putImageData(pixels,0,0);
    for(let i=0;i<selected.hotspots.length;i++){
      const tag=selected.hotspots[i],pin=activePins[i],p=proj(tag.point);
      const back=(tag.side==="bottom"&&sp>-.05)||(tag.side==="top"&&sp<.05);
      pin.hidden=!labels||back||(selected.id==="screen"&&i>=5&&i!==focus)||p[0]<10||p[1]<10||p[0]>w-10||p[1]>h-10;
      pin.style.left=p[0]+"px";pin.style.top=p[1]+"px";
    }
    canvas.dataset.triangles=String(model.faces.length);canvas.dataset.yaw=yaw.toFixed(3);
    canvas.dataset.pitch=pitch.toFixed(3);canvas.dataset.zoom=zoom.toFixed(3);canvas.dataset.part=selected.id;
  }
  function chooseSpot(i){
    focus=i;const t=selected.hotspots[i];
    if(t.side==="bottom"&&Math.sin(pitch)>-.1){yaw=Math.PI;pitch=-1.38;}
    if(t.side==="top"&&Math.sin(pitch)<.1){yaw=-.15;pitch=1.38;}
    activePins.forEach((el,n)=>el.classList.toggle("on",n===focus));
    featureButtons.forEach((el,n)=>{el.classList.toggle("on",n===focus);el.setAttribute("aria-pressed",String(n===focus));});
    byId("focus").textContent="已选 "+(i+1)+" · "+t.text;schedule();
  }
  function home(){[yaw,pitch]=selected.view;zoom=1;schedule();}
  function pose(action){
    if(action==="home")home();
    else { [yaw,pitch]=action==="top"?[0,Math.PI/2]:action==="bottom"?[Math.PI,-Math.PI/2]:[0,.04];schedule(); }
  }
  function magnify(factor){zoom=Math.min(4,Math.max(.5,zoom*factor));schedule();}
  function changeKey(id){
    selected=byKey.get(id);if(!selected)return;
    const p=selected;model=null;focus=-1;home();byId("part").value=id;
    location.replace("#"+encodeURIComponent(id));byId("shown").textContent=p.title;
    for(const [field,text] of Object.entries({name:p.title,spec:p.spec,qty:"清点口径 · "+p.qty,feature:p.feature,check:p.check,focus:""}))byId(field).textContent=text;
    byId("download").href=p.model;byId("download").download=id+".glb";
    const ref=byId("ref");ref.replaceChildren();
    if(p.reference[1]){const a=document.createElement("a");a.href=p.reference[1];a.textContent=p.reference[0]+"（联网查阅）";a.target="_blank";a.rel="noopener";ref.append(a);}
    else ref.textContent="比对依据 · "+p.reference[0];
    const pins=byId("pins"),list=byId("landmarks");pins.replaceChildren();list.replaceChildren();activePins=[];featureButtons=[];
    p.hotspots.forEach((t,i)=>{
      const pin=document.createElement("button"),btn=document.createElement("button");
      pin.className="pin";pin.textContent=String(i+1);pin.title=t.text;pin.setAttribute("aria-label",t.text);pin.hidden=true;
      btn.textContent=(i+1)+" · "+t.text;btn.setAttribute("aria-pressed","false");
      pin.onclick=btn.onclick=()=>chooseSpot(i);pins.append(pin);list.append(btn);activePins.push(pin);featureButtons.push(btn);
    });
    if(cache.has(id)){model=cache.get(id);schedule();return;}
    if(loading.has(id))return;
    loading.add(id);
    const script=document.createElement("script");script.src="offline/"+id+".js";
    script.onload=()=>script.remove();
    script.onerror=()=>{loading.delete(id);if(selected.id===id)byId("focus").textContent="本机缺少模型文件，请复制完整 atlas 文件夹。";script.remove();};
    document.head.append(script);
  }
  window.atlasModel=(id,encoded)=>{
    loading.delete(id);let parsed;
    try{parsed=parseGLB(encoded);}catch(e){if(selected.id===id)byId("focus").textContent="模型打开失败："+e.message;return;}
    cache.set(id,parsed);if(selected.id===id){model=parsed;schedule();}
  };
  function populate(group,id){
    const sel=byId("part");sel.replaceChildren();const parts=catalogue.filter((p)=>!group||p.group===group);
    for(const p of parts)sel.add(new Option(p.title+" · "+p.spec,p.id));
    changeKey(parts.some((p)=>p.id===id)?id:parts[0].id);
  }
  byId("group").add(new Option("所有器件（"+catalogue.length+"）",""));
  for(const g of new Set(catalogue.map((p)=>p.group)))byId("group").add(new Option(g,g));
  byId("group").onchange=(e)=>populate(e.target.value,selected.id);
  byId("part").onchange=(e)=>changeKey(e.target.value);
  document.querySelectorAll("[data-pose]").forEach((b)=>b.onclick=()=>pose(b.dataset.pose));
  byId("larger").onclick=()=>magnify(1.2);byId("smaller").onclick=()=>magnify(1/1.2);
  byId("labels").onclick=()=>{labels=!labels;byId("labels").setAttribute("aria-pressed",String(labels));byId("labels").textContent=labels?"热点开":"热点关";schedule();};
  canvas.addEventListener("wheel",(e)=>{e.preventDefault();magnify(Math.exp(-Math.max(-180,Math.min(180,e.deltaY))*.0018));},{passive:false});
  const distance=()=>{const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y);};
  canvas.addEventListener("pointerdown",(e)=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2)lastTouch=distance();});
  canvas.addEventListener("pointermove",(e)=>{
    const prev=pointers.get(e.pointerId);if(!prev)return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pointers.size===2){const d=distance();if(lastTouch>2&&d>2)magnify(d/lastTouch);lastTouch=d;}
    else {yaw-=(e.clientX-prev.x)*.012;pitch=Math.max(-Math.PI/2,Math.min(Math.PI/2,pitch+(e.clientY-prev.y)*.012));schedule();}
  });
  const released=(e)=>pointers.delete(e.pointerId);
  canvas.addEventListener("pointerup",released);canvas.addEventListener("pointercancel",released);canvas.addEventListener("lostpointercapture",released);
  canvas.addEventListener("keydown",(e)=>{
    const step=.12;if(e.key==="ArrowLeft")yaw-=step;else if(e.key==="ArrowRight")yaw+=step;
    else if(e.key==="ArrowUp")pitch=Math.min(Math.PI/2,pitch+step);else if(e.key==="ArrowDown")pitch=Math.max(-Math.PI/2,pitch-step);
    else if(e.key==="+"||e.key==="=")magnify(1.2);else if(e.key==="-")magnify(1/1.2);else if(e.key==="Home")home();else return;
    e.preventDefault();schedule();
  });
  new ResizeObserver(schedule).observe(stage);
  populate("",decodeURIComponent(location.hash.slice(1)));
})();
