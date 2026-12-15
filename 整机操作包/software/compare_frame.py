"""Use exactly the same decoded sample pairs with the existing C and Python engines.

Windows uses Visual Studio's compiler if present. The staging directory contains
a copy of the four firmware files and the fault test, never a board connection.
"""
import argparse, hashlib, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0,str(HERE))
import scope_ref,check_dsp

def execute(argv,folder):
    result=subprocess.run(argv,cwd=folder,capture_output=True,timeout=120,
        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    output=(result.stdout+result.stderr).decode('utf-8','replace')
    if result.returncode:
        raise RuntimeError(output[-2500:] or f"工具退出码 {result.returncode}")
    return output.strip()

def build_native(root,dest):
    dest.mkdir(parents=True,exist_ok=True)
    fingerprint=hashlib.sha256()
    files=['dsp.c','dsp.h','sampling.c','sampling.h','tests/auto_policy.c']
    for name in files:
        data=(root/name).read_bytes()
        fingerprint.update(data)
        target=dest/name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)
    if os.name=="nt":
        setup=sorted(Path(os.environ.get("ProgramFiles","C:/Program Files")).glob("Microsoft Visual Studio/*/*/Common7/Tools/VsDevCmd.bat"))
        if not setup and not shutil.which("cl"):
            raise RuntimeError("找不到微软 C 编译器，请安装 Visual Studio 的“使用 C++ 的桌面开发”组件。")
        init=f'call "{setup[-1]}" -arch=x64 -host_arch=x64 -no_logo || exit /b 10\n' if setup else ""
        (dest/"compile.cmd").write_text("@echo off\n"+init+
           "cl /nologo /O2 /utf-8 /std:c11 /LD dsp.c /link /EXPORT:scope_analyze /OUT:engine.dll || exit /b 1\n"
           "cl /nologo /O2 /utf-8 /std:c11 sampling.c tests\\auto_policy.c /Fe:policy.exe || exit /b 2\n",encoding="mbcs")
        execute(["cmd.exe","/d","/c","compile.cmd"],dest)
        dll,exe=dest/"engine.dll",dest/"policy.exe"
    else:
        execute(["cc","-O2","-std=c11","-fPIC","-shared","dsp.c","-lm","-o","engine.so"],dest)
        execute(["cc","-O2","-std=c11","sampling.c","tests/auto_policy.c","-lm","-o","policy"],dest)
        dll,exe=dest/"engine.so",dest/"policy"
    return dll,exe,fingerprint.hexdigest()

def finite(v):
    return float(v) if math.isfinite(v) else None

def replay(meta,raw,library):
    volts=scope_ref.decode(meta,raw)
    fs=meta["fs_Hz"]
    ref=scope_ref.measure(volts,fs)
    r=check_dsp.reader(library)(volts,fs,1)
    nfft=1<<(min(len(volts),4096).bit_length()-1)
    ref["spectrum_aligned"]=scope_ref.peaks(volts[-nfft:,0],fs)
    c={"valid":bool(r.valid),"trigger":bool(r.triggered),
       "kind":{1:"sine",2:"square",3:"triangle"}.get(r.kind)}
    if r.valid:
        for key,field in (("frequency_Hz","hz"),("vpp_V","vpp"),("dc_V","dc"),
                          ("rms_total_V","rms"),("phase_deg","phase"),("duty_pct","duty")):
            c[key]=finite(getattr(r,field))
    c["spectrum"]=[dict(Hz=finite(f),Vpeak=finite(a)) for f,a in zip(r.peak_hz,r.peak_mag) if f>0 and a>0]
    issues=[]
    if meta.get("range",[0,0])[0]!=meta.get("range",[0,0])[1]:
        c["phase_deg"]=None
        issues.append("两路档位不同，不能使用这次相位读数。")
    if meta.get("source")!="board":issues.append("合成数据或来源待核对的导入记录，仅用于分析。")
    if meta.get("calibrated")!=[1,1]:issues.append("缺少两路实测换算系数，不能作为校准后的精度证据。")
    if not r.valid:issues.append("板端算法未获得可信周期，请看起点个数和采样率。")
    x=volts[:,0]
    lo,hi=np.quantile(x,[.005,.995]);mid=float((lo+hi)/2)
    loc=np.flatnonzero((x[:-1]<=mid)&(x[1:]>mid))
    edges=loc+(mid-x[loc])/(x[loc+1]-x[loc])
    # Display an un-decimated excerpt. Both algorithms used the full frame.
    left=max(0,int(edges[0])-8) if len(edges)>0 else 0
    right=min(len(volts),left+4096)
    if len(edges)>3:right=min(right,int(edges[3])+10)
    if len(volts)<=512:left,right=0,len(volts)
    return dict(meta=meta,python=ref,c=c,fft_samples=nfft,issues=issues,
                mean_codes=raw.mean(axis=0).tolist(),start=left,mid=mid,edges=edges[:64].tolist(),
                codes=raw[left:right].tolist(),view=volts[left:right].round(8).tolist())

def main():
    if not __debug__:raise RuntimeError("请勿禁用断言。")
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prefix",nargs="?",help="JSON 与 CSV 的共同文件名前缀。不填写则运行电脑测试。")
    ap.add_argument("--json",action="store_true")
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        dll,exe,digest=build_native(HERE.parent/"firmware",Path(directory))
        # Load the newly built library in a child process so Windows releases its file handle.
        script = ("import sys;sys.path.insert(0,sys.argv[1]);import compare_frame;"
                  "compare_frame.worker(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5])")
        cmd=[sys.executable,"-I","-X","utf8","-c",script,str(HERE),str(dll),digest,
             str(Path(args.prefix).resolve()) if args.prefix else "","full" if args.json else "brief"]
        print(execute(cmd,Path(directory)))
        if not args.prefix:print(execute([str(exe)],Path(directory)))

def worker(dll,digest,prefix,mode):
    if prefix:
        meta,raw=scope_ref.load(prefix)
        result=replay(meta,raw,dll)
        result["engine"]=digest
        if mode=="brief":
            for k in ("codes","view"):result.pop(k)
        print(json.dumps(result,allow_nan=False,ensure_ascii=False,indent=None if mode=="full" else 2))
    else:
        print("Computer tests only. C sources:",digest)
        check_dsp.run(dll)

if __name__=="__main__": main()
