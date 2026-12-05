"""Print local HTML with Chromium and record image boxes for the PDF 3D controls."""
from pathlib import Path
import base64,contextlib,json,os,subprocess,sys,tempfile,time
import requests,websocket

def run(folder):
    folder=Path(folder).resolve()
    exe=next(Path(p) for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if Path(p).exists())
    with tempfile.TemporaryDirectory(prefix="e2-manual-browser-",ignore_cleanup_errors=True) as profile:
        proc=subprocess.Popen([str(exe),"--headless=new","--disable-extensions","--disable-gpu","--disable-background-networking","--no-first-run","--remote-debugging-port=0","--remote-allow-origins=*","--user-data-dir="+profile,"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(140):
                portfile=Path(profile)/"DevToolsActivePort"
                if portfile.exists():
                    lines=portfile.read_text().splitlines()
                    if lines:break
                time.sleep(.1)
            port=int(lines[0]);tab=requests.get(f"http://127.0.0.1:{port}/json",timeout=6).json()[0]
            ws=websocket.create_connection(tab["webSocketDebuggerUrl"],timeout=180,suppress_origin=True)
            seq=0
            def send(method,params=None):
                nonlocal seq
                seq+=1;requestid=seq
                ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
                while True:
                    msg=json.loads(ws.recv())
                    if msg.get("id")==requestid:
                        if "error" in msg:raise RuntimeError(msg["error"])
                        return msg.get("result",{})
            send("Page.enable");send("Runtime.enable")
            send("Emulation.setEmulatedMedia",{"media":"print"})
            send("Page.navigate",{"url":(folder/"book.html").as_uri()})
            def ev(script):
                return send("Runtime.evaluate",{"expression":script,"returnByValue":True,"awaitPromise":True})["result"].get("value")
            for _ in range(220):
                if ev("document.readyState==='complete' && document.querySelectorAll('section').length>0"):break
                time.sleep(.12)
            assert ev("Promise.all([...document.images].map(i=>i.decode())).then(()=>document.fonts.ready).then(()=>true)")
            assert ev("""(()=>{const f=document.querySelector('.toc').closest('figure').getBoundingClientRect();return [...document.querySelectorAll('.toc a')].every(n=>{let r=n.getBoundingClientRect();return r.top>=f.top && r.bottom<=f.bottom})})()"""), "chapter link clipped"
            data=ev("""[...document.querySelectorAll('section.page')].map((p,i)=>{
              const end=p.querySelector('.note')||p.querySelector('.fix'),foot=p.querySelector('footer');
              const room=()=>foot.getBoundingClientRect().top-end.getBoundingClientRect().bottom;
              if(room()<8)p.classList.add('tight','compact');
              const pg=p.getBoundingClientRect(),img=p.querySelector('figure').getBoundingClientRect();
              return {page:i+1,gap:Math.round(room()),x:img.x-pg.x,y:img.y-pg.y,w:img.width,h:img.height,pw:pg.width,ph:pg.height}
            })""")
            (folder/"layout.json").write_text(json.dumps(data),encoding='utf8')
            bad=[q for q in data if q["gap"]<3]
            if bad:raise ValueError("content/footer conflict "+str(bad))
            output=send("Page.printToPDF",{"printBackground":True,"preferCSSPageSize":True,"displayHeaderFooter":False,"generateTaggedPDF":False,"paperWidth":8.27,"paperHeight":11.69,"marginTop":0,"marginBottom":0,"marginLeft":0,"marginRight":0})
            (folder/"raw.pdf").write_bytes(base64.b64decode(output["data"]));print("print",len(data),"minimum space before footer (px)",min(q["gap"] for q in data))
            ws.close()
        finally:
            proc.terminate();proc.wait(timeout=12)
if __name__=="__main__":run(sys.argv[1])
