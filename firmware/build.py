"""Build the NUCLEO-H753ZI reference firmware from a fresh tree, using only GCC + Python."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--gcc-bin", type=Path, help="directory containing arm-none-eabi-gcc")
parser.add_argument("--output", type=Path, default=Path("build"))
args = parser.parse_args()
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
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
run([tool("gcc"), "--version"])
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
