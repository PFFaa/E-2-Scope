"""Print both independent DC calibration observations without changing the board."""
import sys, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scope_ref import load,decode

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prefix",help="采样文件的共同前缀")
    args=ap.parse_args()
    m,raw=load(args.prefix)
    v=decode(m,raw)
    print("来源",m.get("source","未知"),"板号",m.get("board_id","未知"),"位数",m["bits"],"量程",m.get("range"))
    for i in range(2):
        print(f"CH{i+1}  平均读数 {raw[:,i].mean():.5f}   换算后 {v[:,i].mean():.6f} V")
    print("本行结果只适用于稳定的直流。请核对输入口实测电压、本帧量程和系数来源。")
if __name__=="__main__":main()
