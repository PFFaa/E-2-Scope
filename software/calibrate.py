"""Produce CAL values from two actual input voltages and averaged raw ADC codes."""
import argparse, math

def coefficients(code_a,volt_a,code_b,volt_b,bits):
    if bits not in (10,12):raise ValueError("请选择 10 位或 12 位")
    values=[code_a,volt_a,code_b,volt_b]
    if not all(math.isfinite(x) for x in values):raise ValueError("读数必须为有限值")
    if min(code_a,code_b)<0 or max(code_a,code_b)>=2**bits:raise ValueError("原始码不在位深内")
    if abs(code_b-code_a)<8:raise ValueError("两点过近；选择相隔更远且均未削顶的实测输入")
    slope=1e6*(volt_b-volt_a)/(code_b-code_a)
    intercept=volt_a*1e6-code_a*slope
    if slope>=0:raise ValueError("本机前端反相，斜率应为负。核通道、接线和读数。")
    if not -100000 < round(slope,6) < -1 or not abs(intercept)<=25000000:raise ValueError("系数超过本机可用范围，请核对输入是伏还是毫伏。")
    return slope,intercept
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("channel",type=int,choices=[1,2]);ap.add_argument("range",type=int,choices=[0,1])
    ap.add_argument("bits",type=int,choices=[10,12])
    for name in ("code_a","volt_a","code_b","volt_b"):ap.add_argument(name,type=float)
    a=ap.parse_args()
    slope,intercept=coefficients(a.code_a,a.volt_a,a.code_b,a.volt_b,a.bits)
    print(f"CAL {a.channel} {a.range} {a.bits} {slope:.6f} {intercept:.3f}")
