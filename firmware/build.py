"""Build the NUCLEO-H753ZI reference firmware from a fresh tree, using only GCC + Python."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import shutil
import json
import tempfile
import uuid
import time
import sys
import subprocess

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
from program import source_hash, exclusive
from verify_image import checked
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--gcc-bin", type=Path, help="directory containing arm-none-eabi-gcc")
parser.add_argument("--output", type=Path, default=Path("build"))
args = parser.parse_args()
dest = args.output.resolve()
dest.mkdir(parents=True, exist_ok=True)
guard=exclusive(dest/".building.lock")
guard.__enter__()
import atexit
atexit.register(guard.__exit__,None,None,None)
build_id = uuid.uuid4().hex
def publish(data):
    tmp = dest/(".build-"+build_id+".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    os.replace(tmp,dest/"build.json")
publish({"id":build_id,"status":"incomplete"})
source_before=source_hash(ROOT)
tool_dir = args.gcc_bin or os.environ.get("ARM_GCC_BIN")
if not tool_dir and shutil.which("arm-none-eabi-gcc"):
    tool_dir = Path(shutil.which("arm-none-eabi-gcc")).parent
if not tool_dir:
    candidates = sorted(Path("C:/ST").glob("STM32CubeIDE*/STM32CubeIDE/plugins/*gnu-tools*/tools/bin/arm-none-eabi-gcc.exe"))
    if candidates:
        tool_dir = candidates[-1].parent
if not tool_dir:
    parser.error("Install the Arm GNU Toolchain or STM32CubeIDE, or pass --gcc-bin.")
def tool(name):
    return str(Path(tool_dir) / ("arm-none-eabi-" + name + (".exe" if os.name == "nt" else "")))
def run(argv):
    subprocess.run(list(map(str, argv)),check=True)
out = Path(tempfile.mkdtemp(prefix="job-",dir=dest))
out = Path(os.path.relpath(out,ROOT)) if out.drive == ROOT.drive else out
version = subprocess.check_output([tool("gcc"),"--version"],text=True).splitlines()[0]
print(version)
arch = ["-mcpu=cortex-m7", "-mthumb", "-mfpu=fpv5-d16", "-mfloat-abi=hard"]
flags = arch + ["-Os", "-ffunction-sections", "-fdata-sections", "-DSTM32H753xx", "-DHSE_VALUE=8000000UL", "-DUSE_HAL_DRIVER", "-DUSE_PWR_LDO_SUPPLY", "-std=gnu11", "-I.", "-Ivendor/device", "-Ivendor/core", "-Ivendor/hal/Inc"]
sources = sorted(Path(".").glob("*.c")) + sorted(Path("vendor/hal/Src").glob("*.c")) + [Path("vendor/device/system_stm32h7xx.c"), Path("vendor/device/startup_stm32h753xx.s")]
def compile_one(src):
    obj = out / ("_".join(src.parts) + ".o")
    run([tool("gcc"), *flags, "-c", src, "-o", obj])
    return obj
with ThreadPoolExecutor(max_workers=min(os.cpu_count() or 2, 8)) as pool:
    objects = list(pool.map(compile_one,sources))
elf = out / "E2Scope.elf"
run([tool("gcc"), *arch, "-Tscope.ld", "-nostartfiles", "--specs=nano.specs", "--specs=nosys.specs", "-Wl,--gc-sections", "-u", "_printf_float", "-Wl,-Map=" + str(out/"E2Scope.map"), *objects, "-Wl,--start-group", "-lc", "-lm", "-lgcc", "-lnosys", "-Wl,--end-group", "-o", elf])
for fmt,ext in [("ihex","hex"),("binary","bin")]:
    dst = out / ("E2Scope." + ext)
    run([tool("objcopy"), "-O",fmt,elf,dst])
    print(dst.name,sha256(dst.read_bytes()).hexdigest())
run([tool("size"),elf])

digest,*_ = checked((out/"E2Scope.hex").read_bytes())
if source_hash(ROOT)!=source_before:
    sys.exit("编译时源码发生变化，本次结果不能选用。")
for ext in ("elf","map","bin","hex"):
    target = "E2Scope."+ext
    os.replace(out/target, dest/target)
publish({"id":build_id,"status":"verified","sha256":digest,"source":source_before,
         "compiler":version,"directory":str(ROOT),"built":time.time()})
# Only disposable intermediate objects from this uniquely created build.
for obj in objects:
    obj.unlink(missing_ok=True)
out.rmdir()
print("Verified:",dest/"E2Scope.hex")
