"""Collect a stopped, paired board frame from USB VCP or a saved terminal log."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
from scope_ref import decode, save

def parse(lines,source="imported"):
    synthetic=False
    meta=None
    lines=iter(lines)
    for line in lines:
        line=line.strip()
        if "SYNTHETIC" in line.upper(): synthetic=True
        if line.startswith("ERR "): raise ValueError(line)
        if line.startswith("BEGIN "):
            meta=json.loads(line[6:])
            break
    if not isinstance(meta,dict) or not meta:raise ValueError("没有帧头 BEGIN")
    header=next(lines,"").strip()
    if header!="i,ch1_code,ch2_code":raise ValueError("帧头后缺少 CSV 表头")
    count=meta.get("N_pairs")
    for field in ("range","calibrated","slope_uv_per_code","intercept_uv"):
        a=meta.get(field)
        if not isinstance(a,list) or len(a)!=2 or any(type(v) not in (int,float) or not np.isfinite(v) for v in a):
            raise ValueError(f"缺少两路有效的 {field} 数据")
    for k in ("calibrated","range"):
        if any(type(i)!=int or i not in (0,1) for i in meta[k]):raise ValueError(f"{k} 必须是两路档位或状态")
    if type(meta.get("flags"))!=int or meta["flags"]<0:raise ValueError("缺少有效的采集状态")
    if not isinstance(meta.get("board_id"),str) or not meta["board_id"]:raise ValueError("记录缺少设备标识")
    if meta.get("source")=="synthetic" or any(w in str(meta.get("board_id","")).upper() for w in ("LEARN","PRACTICE","DEMO","SYNTH")) or meta.get("fs_source")=="PRACTICE":
        synthetic=True
    if not isinstance(count,int) or not 32<=count<=131072:raise ValueError("帧长无效")
    raw=[]
    for i in range(count):
        row=next(csv.reader([next(lines,"").strip()]),[])
        if len(row)!=3 or int(row[0])!=i:raise ValueError(f"样对 {i} 缺失或编号不符")
        raw.append([int(row[1]),int(row[2])])
    if next(lines,"").strip()!="END":raise ValueError("串口记录不完整，缺 END")
    raw=np.asarray(raw,dtype=np.int64)
    meta.update(source="synthetic" if synthetic else source,slope_V_per_code=[v*1e-6 for v in meta["slope_uv_per_code"]],
                intercept_V=[v*1e-6 for v in meta["intercept_uv"]])
    # Preserve error flags, so failed trials can still be archived. Reject malformed data.
    decode(dict(meta,flags=0),raw)
    return meta,raw

def get_lines(port):
    from serial import Serial
    with Serial(port,115200,timeout=2) as link:
        link.reset_input_buffer()
        link.write(b"DUMP\r\n")
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            s=link.readline()
            if s:yield s.decode("ascii").strip()
        raise TimeoutError("90 秒未收到完整帧，请检查串口和固件 INFO")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    src=ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--port",help="USB Virtual COM 端口，如 COM5")
    src.add_argument("--log",type=Path,help="原始串口文本，含 BEGIN 到 END")
    ap.add_argument("prefix",help="新前缀，不能覆盖已有记录")
    args=ap.parse_args()
    if args.log:
        with args.log.open(encoding="utf-8-sig") as stream:meta,raw=parse(iter(stream))
    else:
        received=[]
        def record():
            for line in get_lines(args.port):
                received.append(line)
                yield line
        out=Path(args.prefix).with_suffix(".uart.txt")
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("x",encoding="ascii") as archive:
            try:meta,raw=parse(iter(record()),"board")
            finally:archive.write("\n".join(received)+"\n")
    save(args.prefix,meta,raw)
    print(f"{len(raw)} 对样本  板号 {meta['board_id']}  校准 {meta.get('calibrated')}  flags={meta.get('flags')}")
    if meta.get("source")!="board" or not all(meta.get("calibrated",[])) or meta.get("flags"):
        print("来源未经实物确认、含名义系数或有异常，请按原始诊断记录使用。")

if __name__=="__main__":main()
