"""Select one attested HEX. All reads and writes use those exact bytes.

No implicit choice of artifact, full-chip erase, option-byte changes or blind retries.
The two last sectors of bank 2 contain the calibration journal. Program images
are confined to bank 1 by verify_image.checked. This module never writes at import.
"""
from __future__ import annotations
import argparse, contextlib, dataclasses, hashlib, json, os, re, shutil
import struct, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from verify_image import checked
TOOLS=ROOT.parent/"tools"
ARCHIVE="6bfd3c97135aafef8affc9af1acf34fd0e2b9ca26044506f6abd7f95b7630052"
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)

@contextlib.contextmanager
def exclusive(path):
    """OS releases the lock even if a build or a tool is interrupted."""
    path.parent.mkdir(parents=True,exist_ok=True)
    with open(path,"a+b") as f:
        f.seek(0)
        try:
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("另一个窗口正在使用该设备或输出目录。请等它结束。") from exc
        yield

def device_lock():
    return exclusive(Path(tempfile.gettempdir())/"E2Scope-USB.lock")

def source_hash(root):
    """Match the compilation inputs only. Excludes build products and notes."""
    paths=[p for p in root.iterdir() if p.is_file() and
           (p.suffix.lower() in (".c",".h",".ld") or p.name=="build.py")]
    paths += [p for p in (root/"vendor").rglob("*") if p.suffix.lower() in (".s",".c",".h") and p.is_file()]
    h=hashlib.sha256()
    for p in sorted(paths,key=lambda p:p.relative_to(root).as_posix()):
        h.update(p.relative_to(root).as_posix().encode()+b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()

def inside(root,p):
    if not p.resolve().is_relative_to(root.resolve()):
        raise ValueError("文件指向工程目录外。请检查快捷方式和文件来源。")
    return p

def signature(hex_path):
    if not hex_path.is_file() or not 20<hex_path.stat().st_size<4000000:
        raise ValueError(f"缺少有效的程序文件 {hex_path}")
    return hex_path.read_bytes()

@dataclasses.dataclass
class Artifact:
    kind: str
    path: Path
    content: bytes
    digest: str
    image: dict
    origin: dict

    def summary(self):
        end=max(self.image)
        return dict(kind=self.kind, path=str(self.path), sha256=self.digest,
                    size=len(self.image), first="0x08000000", last=f"0x{end:08X}",
                    sectors=("第一个存储区的第 0 号扇区" if end<0x08020000 else
                             f"第一个存储区的 0 至 {(end-0x08000000)//0x20000} 号扇区"),
                    origin=self.origin)

def select(kind,root=ROOT,expect=None):
    root=Path(root).resolve()
    if kind=="reference":
        manifest=inside(root,root/"images/SHA256SUMS")
        m=re.fullmatch(r"([A-Fa-f0-9]{64})\s+e2scope\.hex",manifest.read_text(encoding="ascii").strip())
        if not m: raise ValueError("参考程序的校验清单格式不对。")
        meta={"sha256":m[1],"name":"随包参考程序"}
        f=inside(root,root/"images/e2scope.hex")
    elif kind in ("build","release"):
        base=root/kind
        description=inside(root,base/(kind+".json"))
        if not description.is_file():
            raise ValueError("还没有团队定稿清单。不能用其他程序代替。" if kind=="release" else
                             "没有本次编译成功的记录。请重新从对应源码生成文件。")
        meta=json.loads(description.read_text(encoding="utf-8"))
        if not isinstance(meta,dict) or meta.get("status")!="verified" or not re.fullmatch("[a-f0-9]{64}",str(meta.get("sha256"))):
            raise ValueError("生成未完成或清单错误。请先检查上次编译日志。")
        if kind=="build" and meta.get("source")!=source_hash(root):
            raise ValueError("编译后代码已经变化，请重新编译这份代码。")
        if kind=="release" and (not re.fullmatch("[0-9a-f]{40}",str(meta.get("commit"))) or
                               not all(meta.get(k) for k in ("board","evidence","source","compiler","owner"))):
            raise ValueError("定稿缺少提交号、负责人、对应源码或实测说明。")
        f=inside(root,base/"E2Scope.hex")
    else:
        raise ValueError("请选择随包参考、本次编译或已审核的团队定稿。")
    data=signature(f)
    digest,image,_,_=checked(data,meta["sha256"])
    if expect and digest.lower()!=expect.lower():
        raise ValueError("选定的文件内容已经改变。请重新核对文件。")
    return Artifact(kind,f,data,digest,image,meta)

def freeze(root,commit,board,evidence,owner):
    """Export a candidate after human review. Never publish or replace a release."""
    art=select("build",root)
    if not (re.fullmatch(r"[0-9a-f]{40}",commit) and all(s.strip() for s in (board,evidence,owner))):
        raise ValueError("请填写源码的完整提交号、实物编号、实测记录位置和审核人。")
    # Only the canonical Git checkout can declare a team release. ZIP copies
    # remain fully usable for selection, comparison and local testing.
    root=Path(root).resolve()
    if root.name!="firmware" or not (root.parent/".git").exists():
        raise ValueError("请在团队 Git 仓库的 firmware 目录核准定稿。操作包可使用已核准的文件。")
    revision=run(["git","--no-optional-locks","rev-parse","HEAD"],root.parent).strip()
    if revision!=commit:
        raise ValueError("提交号不是当前源码所在的版本。请先核对团队提交。")
    latest=run(["git","--no-optional-locks","status","--porcelain","--untracked-files=all","--","firmware"],root.parent)
    if latest.strip() or source_hash(root)!=art.origin["source"]:
        raise ValueError("程序目录还有未提交的改动，不能给它标上这次提交号。")
    directory=inside(root,root/"release")
    directory.mkdir(exist_ok=False)
    with open(directory/"E2Scope.hex","xb") as f:f.write(art.content)
    meta={k:art.origin[k] for k in ("id","status","compiler","source","sha256")}
    meta.update(commit=commit,board=board,evidence=evidence,owner=owner)
    with open(directory/"release.json","x",encoding="utf-8") as f:
        json.dump(meta,f,ensure_ascii=False,indent=2)
    return select("release",root)

def cli_path():
    found=shutil.which("STM32_Programmer_CLI.exe")
    if found:return Path(found)
    normal=Path(os.getenv("ProgramFiles","C:/Program Files"))/"STMicroelectronics/STM32Cube/STM32CubeProgrammer/bin/STM32_Programmer_CLI.exe"
    if normal.is_file():return normal
    installed=sorted(Path("C:/ST").glob("STM32CubeIDE*/STM32CubeIDE/plugins/*cubeprogrammer*/tools/bin/STM32_Programmer_CLI.exe"))
    return installed[-1] if installed else None

def run(args,cwd=None,timeout=45):
    p=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,timeout=timeout,creationflags=FLAGS)
    data=(p.stdout+b"\n"+p.stderr).decode("utf-8","replace")
    data=re.sub(r"\x1b\[[0-9;]*[mJK]","",data).replace("\r","\n")
    if p.returncode or re.search(r"(?im)^\s*(?:error|fatal)\s*:",data):
        raise RuntimeError(f"工具没有成功结束，退出码 {p.returncode}。\n{data[-1700:]}")
    return data

def probe_serials(log):
    # CubeProgrammer -l st-link shows ST-LINK SN or ST-LINK S/N.
    return list(dict.fromkeys(x.upper() for x in re.findall(r"(?im)^\s*(?:ST[- ]?LINK\s+)?(?:S/?N|serial number)\s*:\s*([A-Za-z0-9]{8,64})\s*$",log)))

def one_probe(ids,expected=None):
    if len(ids)!=1:raise ValueError("没有找到下载器。检查主板 CN1、传数据的 USB 线和驱动。" if not ids else "检测到多个下载器。只保留本次要操作的主板。")
    if not re.fullmatch("[a-zA-Z0-9]{8,64}",ids[0]) or expected and ids[0].upper()!=expected.upper():
        raise ValueError("下载器编号已变化。请重新核对目标板。")
    return ids[0]

def cpu_from(data,serial):
    # Binary reads avoid parsing localized diagnostic output. Same order as HAL_GetUIDw0..2.
    if len(data)!=16: raise ValueError("芯片身份读取不完整，停止操作。")
    dev,*uid=struct.unpack("<4I",data)
    if dev&0xfff!=0x450 or uid in ([0]*3,[0xffffffff]*3):
        raise ValueError("芯片编号与目标系列不符，或未读到可信的唯一编号。")
    return {"serial":serial,"uid":"".join(f"{w:08X}" for w in uid),"family":"设备码 450 · 请再看板上 H753ZI 字样"}

class Link:
    def __init__(self,cli=None,offline=False,tools=TOOLS):
        self.cli=None if offline else (cli or cli_path())
        self.tools=tools
        self.mode="CubeProgrammer" if self.cli else "OpenOCD"
    def scan(self):
        if self.cli:return probe_serials(run([self.cli,"-l","st-link"]))
        # Enumerate the physical USB device, not each composite interface.
        script="Get-CimInstance Win32_PnPEntity | Where-Object {$_.Present -and $_.PNPDeviceID -match '^USB\\\\VID_0483&PID_37[0-9A-F]{2}\\\\[A-Za-z0-9]+$'} | ForEach-Object {($_.PNPDeviceID -split '\\\\')[-1]}"
        return sorted(set(s.strip().upper() for s in run(["powershell.exe","-NoProfile","-Command",script]).splitlines() if s.strip()))
    def opencmd(self,directory,serial,ops):
        arc=self.tools/"openocd-win64.zip"
        if not arc.is_file() or hashlib.sha256(arc.read_bytes()).hexdigest()!=ARCHIVE:
            raise ValueError("缺少经过核对的离线工具压缩包。请从整机操作包重新取用。")
        base=directory/"xpack-openocd-0.12.0-7"
        if not base.is_dir():
            with zipfile.ZipFile(arc) as z:z.extractall(directory)
        cmd=[base/"bin/openocd.exe","-s","xpack-openocd-0.12.0-7/openocd/scripts","-f","interface/stlink.cfg",
             "-c","transport select dapdirect_swd","-f","target/stm32h7x_dual_bank.cfg","-c","adapter speed 1800"]
        if serial:cmd+=["-c","adapter serial "+serial]
        for o in ["gdb port disabled","tcl port disabled","telnet port disabled",*ops]:
            cmd+=["-c",o]
        return run(cmd,directory,120)
    def read(self,serial,address,n,directory,name):
        path=directory/name
        if path.exists():path.unlink()
        if self.cli:
            run([self.cli,"-c","port=SWD","sn="+serial,"mode=HOTPLUG","-u",hex(address),str(n),name],directory)
        else:
            self.opencmd(directory,serial,["init",f"dump_image {name} {hex(address)} {n}","shutdown"])
        if not path.is_file() or path.stat().st_size!=n:
            raise ValueError("没有读到完整的芯片内容，请检查连接或读保护。请勿整片擦除。")
        return path.read_bytes()
    def identify(self,expected=None):
        sn=one_probe(self.scan(),expected)
        with tempfile.TemporaryDirectory() as folder:
            d=Path(folder)
            return cpu_from(self.read(sn,0x5c001000,4,d,"device.bin")+self.read(sn,0x1ff1e800,12,d,"uid.bin"),sn)
    def compare(self,target,artifact):
        with tempfile.TemporaryDirectory() as folder:
            data=self.read(target["serial"],0x08000000,max(artifact.image)-0x08000000+1,Path(folder),"code.bin")
        return all(data[k-0x08000000]==b for k,b in artifact.image.items())
    def program(self,target,artifact):
        # The caller obtains explicit user approval for exactly (probe, UID, digest).
        sn=target["serial"]
        if self.identify(sn)!=target:raise ValueError("主板已变化，原确认无效。")
        if checked(artifact.content,artifact.digest)[0]!=artifact.digest:raise ValueError("文件指纹不符")
        if self.compare(target,artifact):return {"state":"matched","log":"程序内容已经匹配，未重复写入。"}
        with tempfile.TemporaryDirectory() as folder:
            d=Path(folder)
            (d/"selected.hex").write_bytes(artifact.content)
            if self.cli:
                log=run([self.cli,"-c","port=SWD","sn="+sn,"-d","selected.hex","-v","-rst"],d,120)
            else:
                log=self.opencmd(d,sn,["program selected.hex verify reset exit"])
        if self.identify(sn)!=target or not self.compare(target,artifact):
            raise RuntimeError("写入后读回未能确认匹配。请保留现场和校准备份，不要自动重试。\n"+log[-1200:])
        return {"state":"verified","log":log[-3000:]}

def main():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap=argparse.ArgumentParser(description="只对选中的文件和唯一的目标板操作")
    ap.add_argument("--kind",choices=["reference","build","release"])
    ap.add_argument("--check",action="store_true",help="只核文件，不连接硬件")
    ap.add_argument("--compare",action="store_true",help="只读比对，禁止写入")
    ap.add_argument("--programmer",type=Path)
    ap.add_argument("--serial")
    ap.add_argument("--offline",action="store_true")
    ap.add_argument("--sha256",help="另外要求与这个完整指纹匹配")
    ap.add_argument("--freeze",nargs=4,metavar=("COMMIT","BOARD","EVIDENCE","OWNER"))
    args=ap.parse_args()
    if args.freeze:
        if args.kind or args.offline or args.check or args.compare:
            raise ValueError("归档与设备操作不能同时进行。")
        print(freeze(ROOT,*args.freeze).summary())
        return
    kind=args.kind
    if not kind:
        if args.check:raise ValueError("请用 --kind 指明要检查哪一份程序。")
        kind={"1":"reference","2":"build","3":"release"}.get(input(
            "1 随包参考   2 本目录刚编译的程序   3 团队定稿\n选择文件来源，直接回车取消 > ").strip())
        if not kind:return
    art=select(kind,ROOT,args.sha256)
    print(json.dumps(art.summary(),ensure_ascii=False,indent=2))
    link=Link(args.programmer, args.offline)
    print("文件检查通过。HEX validated. 尚未检查主板。",link.mode)
    if args.check:
        if args.offline:
            with tempfile.TemporaryDirectory() as folder:link.opencmd(Path(folder),None,["shutdown"])
        return
    with device_lock():
        target=link.identify(args.serial)
        print("下载器",target["serial"],"芯片",target["uid"],target["family"])
        if link.compare(target,art):
            print("板上程序与所选内容匹配，未写入。请看小屏的运行状态。")
            return
        if args.compare:
            raise ValueError("板上内容不匹配，没有写入。")
        answer=art.digest[-6:]+" "+target["uid"][-6:]
        print("板上内容不同。先确认实物为 NUCLEO-H753ZI，待写程序与目标板都正确。",
              "已有校准时请先保存 CALSEE 记录。不要选择整片擦除。",sep="\n")
        approved=time.monotonic()
        if input(f"确认要写入，请输入 {answer}，其余输入均取消 > ").strip()!=answer or time.monotonic()-approved>120:
            print("未写入。")
            return
        if select(kind,ROOT,art.digest).origin!=art.origin:
            raise ValueError("文件来源有变化，请重新核对。")
        info=link.program(target,art)
        print(info["log"])
        print("已读回比对，内容吻合。请看屏幕是否出现 RUN TIME。")
if __name__=="__main__":
    try:main()
    except (ValueError,RuntimeError,FileNotFoundError,OSError,subprocess.SubprocessError,KeyError,EOFError) as exc:
        print("已停止。",str(exc),"\n如果连接中断，请先重新比对，切勿自动重写。",file=sys.stderr)
        sys.exit(2)
