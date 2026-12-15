"""Run the shipping C measurement engine against independent quantized inputs.
Usage: python check_dsp.py path/to/scope_dsp.dll (or .so/.dylib).
"""
import ctypes as ct
import sys
from pathlib import Path
import numpy as np
from scope_ref import CASES, decode, synth, measure

class Reading(ct.Structure):
    _fields_ = [(k,ct.c_float) for k in ("hz","vpp","dc","rms","duty","phase")]
    _fields_ += [(k,ct.c_float*2) for k in ("peak_hz","peak_mag")]
    _fields_ += [("trace",ct.c_float*256),("spectrum",ct.c_float*128)]
    _fields_ += [(k,ct.c_int) for k in ("kind","valid","triggered","periods")]
    _fields_ += [("trace2",ct.c_float*256)]

def reader(path):
    dll=ct.CDLL(str(Path(path).resolve()))
    ptr=ct.POINTER(ct.c_float)
    dll.scope_analyze.argtypes=[ptr,ptr,ct.c_int,ct.c_float,ct.POINTER(Reading),ct.c_int]
    dll.scope_analyze.restype=None
    def c_measure(v,fs,fft):
        x,y=(np.ascontiguousarray(t,dtype=np.float32) for t in v.T)
        out=Reading()
        dll.scope_analyze(x.ctypes.data_as(ptr),y.ctypes.data_as(ptr),len(x),fs,ct.byref(out),fft)
        return out
    return c_measure

def run(path):
    c_measure=reader(path)
    count=0
    for tag,(kind,hz,vpp,dc,duty,phase) in CASES.items():
        for start in (.013,.277,.713):
            meta,raw=synth(tag,start=start)
            v=decode(meta,raw); fs=meta["fs_Hz"]
            r=c_measure(v,fs,tag.startswith("F"))
            ref=measure(v,fs)
            if tag.startswith("F"):
                p=list(r.peak_hz); mag=list(r.peak_mag)
                for actual,want in zip(p,[1000,3000]):assert abs(actual/want-1)<=.02,(tag,p)
                expectation=1/3 if tag=="F1" else .5
                assert abs((mag[1]/mag[0])/expectation-1)<=.1,(tag,mag)
                assert len(ref["spectrum"])==2 and abs((ref["spectrum"][1]["Vpeak"]/ref["spectrum"][0]["Vpeak"])/expectation-1)<=.1
                assert all(abs(pk["Hz"]/f-1)<=.02 for pk,f in zip(ref["spectrum"],p))
            else:
                assert r.valid and r.triggered and r.periods in (2,3), (tag,start,r.valid)
                assert abs(r.hz/hz-1)<=.02 and abs(r.vpp/vpp-1)<=(.10 if tag.startswith("S") else .05),(tag,r.hz,r.vpp)
                assert ref["valid"] and ref["kind"]==kind and abs(ref["vpp_V"]/vpp-1)<=(.10 if tag.startswith("S") else .05)
                assert abs(ref["frequency_Hz"]/r.hz-1)<.02,(tag,ref,r.hz)
                assert r.kind=={"sine":1,"square":2,"triangle":3}[kind],(tag,r.kind)
                if tag.startswith("D"):assert abs(ref["duty_pct"]-100*duty)<=2 and abs(r.duty-100*duty)<=2,(tag,r.duty)
                if tag.startswith("R"):
                    expect=(dc**2+(vpp/2)**2/(2 if kind=="sine" else 3))**.5
                    assert abs(r.rms/expect-1)<=.05 and abs(r.dc-dc)<=.05,(tag,r.rms,r.dc)
                if tag.startswith("P"):assert abs(ref["phase_deg"]-phase)<=3 and abs(r.phase-phase)<=3,(tag,r.phase)
            count+=1
        print(tag, "PASS")
    zero=np.zeros((4096,2))
    assert not c_measure(zero,64000,0).valid
    # Low-end working range, off-grid tone, unknown phase, DC removal in FFT.
    t=np.arange(4096)/64000
    for f,phase in [(100,0),(1337,29),(5000,179)]:
        x=.8*np.sin(2*np.pi*f*t+.31)
        y=.8*np.sin(2*np.pi*f*t+.31+np.deg2rad(phase))
        out=c_measure(np.column_stack([x,y]),64000,0)
        assert out.valid and abs(out.hz/f-1)<.02 and abs(out.phase-phase)<3
    print(f"{count} official synthetic conditions / starting phases + DC and blind inputs passed")
if __name__=="__main__":
    run(sys.argv[1])
