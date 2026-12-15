"""Generate labeled signals and measure captured ADC pairs offline (NumPy)."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

# shape, frequency Hz, peak-to-peak volts, offset V, positive duty, CH2 lead deg.
CASES = {
    "B1": ("sine", 200, 1, 0, .5, 0),
    "B2": ("square", 1000, 2, 0, .5, 0),
    "B3": ("triangle", 10000, 4, 0, .5, 0),
    "B4": ("sine", 50000, .5, 0, .5, 0),
    "H1": ("sine", 200000, 1, 0, .5, 0), "H2": ("sine", 500000, 1, 0, .5, 0),
    "S1": ("sine", 1000, .05, 0, .5, 0), "S2": ("sine", 10000, .1, 0, .5, 0),
    "D1": ("square", 1000, 2, 0, .20, 0), "D2": ("square", 1000, 2, 0, .75, 0),
    "R1": ("sine", 1000, 2, 1, .5, 0), "R2": ("triangle", 1000, 2, -.5, .5, 0),
    "F1": ("square", 1000, 2, 0, .5, 0), "F2": ("two-tone", 1000, 1, 0, .5, 0),
    "P1": ("sine", 1000, 2, 0, .5, 43), "P2": ("sine", 10000, 2, 0, .5, 137),
}

def synth(case, n=8192, fs=None, start=.083):
    shape, hz, vpp, dc, duty, phase = CASES[case]
    fs = fs or (3_200_000 if hz >= 200000 else 1_500_000 if hz > 4500 else 64_000)
    small = case in {"S1", "S2"}
    bits = 10 if hz >= 200000 else 12
    slope = -3.3 / ((2**bits-1) * (30.1/120) * (10.09 if small else 1.0))
    intercept = -.5*(2**bits-1)*slope
    def voltage(shift):
        cycles = (start + shift/360 + np.arange(n)*hz/fs) % 1
        a = 2*np.pi*cycles
        if shape=="sine": y=np.sin(a)
        elif shape=="square": y=np.where(cycles<duty, 1., -1.)
        elif shape=="triangle": y=(2/np.pi)*np.arcsin(np.sin(a))
        else: y=np.sin(a)+.5*np.sin(3*a)
        return dc + vpp*.5*y
    raw = np.column_stack([np.clip(np.rint((voltage(s)-intercept)/slope),0,2**bits-1)
                           for s in (0,phase)]).astype(np.uint16)
    meta = {"source":"synthetic", "case":case, "fs_Hz":fs, "bits":bits,
            "range":["small" if small else "wide"]*2, "slope_V_per_code":[slope]*2,
            "intercept_V":[intercept]*2, "board_id":"SYNTHETIC", "cal_id":"ideal-design",
            "N_pairs":n, "flags":0}
    return meta, raw

def decode(meta, raw):
    if type(meta.get("bits")) is not int or meta["bits"] not in (10,12):
        raise ValueError("必须注明每个读数是 10 位还是 12 位")
    if not np.issubdtype(raw.dtype,np.integer):
        raise ValueError("芯片原始读数必须是整数")
    if type(meta.get("fs_Hz")) not in (int,float):
        raise ValueError("每秒采样数量必须是数字")
    if float(meta["fs_Hz"])<=0 or not np.isfinite(meta["fs_Hz"]):
        raise ValueError("采样率必须是有效的正数")
    if raw.ndim!=2 or raw.shape[1]!=2 or len(raw)<32 or meta.get("N_pairs",len(raw))!=len(raw):
        raise ValueError("帧长或通道数不匹配")
    if np.any((raw<0)|(raw>=2**int(meta["bits"]))) or meta.get("flags",0):
        raise ValueError("原始码超出位深或帧标记有错误")
    slopes=np.array(meta["slope_V_per_code"],dtype=float)
    intercepts=np.array(meta["intercept_V"],dtype=float)
    if slopes.shape!=(2,) or intercepts.shape!=(2,) or not np.all(np.isfinite([slopes,intercepts])) or np.any(slopes>=0) or np.any(slopes<-.1) or np.any(np.abs(intercepts)>25):
        raise ValueError("每通道各须提供有效校准斜率和截距")
    return raw*slopes+intercepts

def peaks(x, fs):
    n=len(x); w=np.hanning(n)
    a=np.abs(np.fft.rfft((x-x.mean())*w))*2/w.sum()
    a[0]*=.5
    if n%2==0: a[-1]*=.5
    candidates=np.flatnonzero((a[1:-1]>a[:-2])&(a[1:-1]>=a[2:]))+1
    usable=[]
    for k in sorted(candidates,key=lambda j:-a[j]):
        if k<2 or a[k]<1e-6 or any(abs(k-j)<4 for j,*_ in usable):continue
        if usable and a[k]<.015*usable[0][2]:break
        l,m,r=np.log(np.maximum(a[k-1:k+2],1e-12))
        delta=float(np.clip(.5*(l-r)/(l-2*m+r),-.5,.5)) if l-2*m+r else 0
        f=(k+delta)*fs/n
        t=2*np.pi*f*np.arange(n)/fs
        co=np.linalg.lstsq(np.column_stack([np.cos(t),np.sin(t),np.ones(n)]),x,rcond=None)[0]
        usable.append((k,float(f),float(np.hypot(co[0],co[1]))))
        if len(usable)==2:break
    return sorted([{"Hz":f,"Vpeak":a} for _,f,a in usable],key=lambda p:p["Hz"])

def measure(volts, fs):
    x,y = volts.T
    pk=peaks(x,fs)
    if not pk or np.ptp(x)<.0002: return {"valid":False,"spectrum":pk}
    lo,hi=np.quantile(x,[.005,.995]); mid=(lo+hi)*.5
    loc=np.flatnonzero((x[:-1]<=mid)&(x[1:]>mid))
    edges=loc+(mid-x[loc])/(x[loc+1]-x[loc])
    if len(edges)<3:return {"valid":False,"spectrum":pk}
    period=np.polyfit(np.arange(len(edges)),edges,1)[0]; f=fs/period
    a,b=np.ceil([edges[0],edges[-1]]).astype(int)
    whole=x[a:b]
    theta=np.arange(len(x))*2*np.pi*f/fs
    def fit(v, order=1):
        return np.linalg.lstsq(np.column_stack([np.cos(order*theta),np.sin(order*theta),np.ones(len(v))]),v,rcond=None)[0]
    c1=fit(x); c2=fit(y)
    near_lo=whole<=lo+.075*(hi-lo); near_hi=whole>=hi-.075*(hi-lo)
    plateau=(near_lo.sum()+near_hi.sum())/len(whole)
    amp=np.hypot(*c1[:2])
    signed=np.angle((c2[0]-1j*c2[1])*(c1[0]+1j*c1[1]),deg=True)
    result={"valid":True,"frequency_Hz":float(f),"dc_V":float(whole.mean()),
            "rms_total_V":float(np.sqrt(np.mean(whole**2))),"spectrum":pk}
    if plateau>.70 and near_hi.any() and near_lo.any():
        result.update(kind="square",vpp_V=float(whole[near_hi].mean()-whole[near_lo].mean()),duty_pct=float(100*np.mean(whole>=mid)))
    elif amp>1e-9 and period>7 and .057<np.hypot(*fit(x,3)[:2])/amp<.19 and plateau<.32:
        result.update(kind="triangle",vpp_V=float(np.sqrt(12)*whole.std()))
    else:
        result.update(kind="sine",vpp_V=float(2*amp))
    if np.std(y)>1e-5 and np.hypot(*c2[:2])**2/2 > .75*np.var(y):
        result["phase_deg"]=float(abs(signed))
    return result

def save(prefix,meta,raw):
    prefix=Path(prefix); prefix.parent.mkdir(parents=True,exist_ok=True)
    files=[prefix.with_suffix(s) for s in (".json",".csv")]
    if any(p.exists() for p in files): raise FileExistsError("请换一个尚未使用的输出名")
    # Reserve both new names exclusively. Archive original raw input separately.
    with files[0].open("x",encoding="utf8") as meta_file:
        try:
            with files[1].open("x",encoding="utf8",newline="") as f:
                out=csv.writer(f); out.writerow(["i","ch1_code","ch2_code"])
                for i,(x,y) in enumerate(raw):out.writerow((i,int(x),int(y)))
            json.dump(meta,meta_file,indent=2,ensure_ascii=False)
        except FileExistsError:
            meta_file.close()
            files[0].unlink()
            raise

def load(prefix):
    prefix=Path(prefix); meta=json.loads(prefix.with_suffix(".json").read_text(encoding="utf-8-sig"))
    with prefix.with_suffix(".csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    if any(int(r["i"])!=i for i,r in enumerate(rows)):raise ValueError("样对索引不连续")
    raw=np.array([[int(r["ch1_code"]),int(r["ch2_code"])] for r in rows],dtype=np.int64)
    return meta,raw

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    make=sub.add_parser("generate"); make.add_argument("case",choices=CASES); make.add_argument("prefix")
    read=sub.add_parser("replay"); read.add_argument("prefix")
    args=ap.parse_args()
    if args.action=="generate": save(args.prefix,*synth(args.case))
    else:
        meta,raw=load(args.prefix)
        print(json.dumps(measure(decode(meta,raw),meta["fs_Hz"]),indent=2,allow_nan=False))
