"""Collect a stopped, paired board frame from USB VCP or a saved terminal log."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
from scope_ref import decode, save

def parse(lines):
    meta=None
    for line in lines:
        line=line.strip()
        if line.startswith("ERR "): raise ValueError(line)
        if line.startswith("BEGIN "):
            meta=json.loads(line[6:])
            break
    if not meta:raise ValueError("没有帧头 BEGIN")
    header=next(lines,"").strip()
    if header!="i,ch1_code,ch2_code":raise ValueError("帧头后缺少 CSV 表头")
    count=meta["N_pairs"]
    if not isinstance(count,int) or not 32<=count<=131072:raise ValueError("帧长无效")
    raw=[]
    for i in range(count):
        row=next(csv.reader([next(lines,"").strip()]),[])
        if len(row)!=3 or int(row[0])!=i:raise ValueError(f"样对 {i} 缺失或编号不符")
        raw.append([int(row[1]),int(row[2])])
    if next(lines,"").strip()!="END":raise ValueError("串口记录不完整，缺 END")
    raw=np.asarray(raw,dtype=np.int64)
    meta.update(source="board",slope_V_per_code=[v*1e-6 for v in meta["slope_uv_per_code"]],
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
            try:meta,raw=parse(iter(record()))
            finally:archive.write("\n".join(received)+"\n")
    save(args.prefix,meta,raw)
    print(f"{len(raw)} 对样本  板号 {meta['board_id']}  校准 {meta.get('calibrated')}  flags={meta.get('flags')}")
    if not all(meta.get("calibrated",[])) or meta.get("flags"):
        print("本帧含名义系数或异常状态，请按原始诊断记录使用。")

if __name__=="__main__":main()
