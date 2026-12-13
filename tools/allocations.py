"""Count successful-workload heap requests in a disposable, single-thread ATL runtime.

Replacing the clock keeps all counter updates and branches out of timing binaries.
The low 36 bits count requested bytes, including the new size on reallocations.
"""
import re
import shutil
import sys
from pathlib import Path

from measure import EXE

UNIT = 1 << 36
COUNTERS = """
@private
var meter int64

func heap_meter() int64 {
    return meter
}
"""


def split(total):
    return divmod(total, UNIT)


def measured_runtime(atl: Path, source: Path, work: Path, target):
    library = work / "stdlib"
    runtime = work / "runtime"
    shutil.copytree(source / "stdlib", library)
    shutil.copytree(source / "runtime", runtime)
    platform = runtime / "platform"
    host = "windows" if sys.platform == "win32" else "unix"
    heap = platform / host / "heap.atl"
    text = heap.read_text(encoding="utf8")
    wrappers = [COUNTERS]
    for name in ("alloc", "resize", "atl_alloc_object"):
        match = re.search(rf"func {name}\((.+?)\) uint64 \{{", text)
        signature = match[0]
        params = ", ".join(arg.split()[0] for arg in match[1].split(", "))
        exported = "@export\n" if name == "atl_alloc_object" else ""
        text = text.replace(exported + signature, signature)
        # Internal alloc calls made by resize/object allocation count only once.
        text = re.sub(rf"\b{name}\(", f"original_{name}(", text)
        wrappers.append(f"""
{exported}{signature}
    meter = meter.wrap_add({UNIT}).wrap_add(size)
    return original_{name}({params})
}}
""")
    heap.write_text(text + "".join(wrappers), encoding="utf8")
    if host == "windows":
        clock = platform / host / "clock.atl"
        text = clock.read_text(encoding="utf8")
        start = text.index("func atl_monotonic_ns() int64 {")
        end = text.index("\n}", start)
        text = (
            "from platform.heap import heap_meter\n" + text[:start]
            + "func atl_monotonic_ns() int64 {\n    return heap_meter()" + text[end:]
        )
    else:
        clock = platform / "unix" / "entry.atl"
        text = clock.read_text(encoding="utf8").replace(
            "from sys.clock import atl_monotonic_ns", "from platform.heap import heap_meter"
        )
        text += "\n@export\nfunc atl_monotonic_ns() int64 {\n    return heap_meter()\n}\n"
    clock.write_text(text, encoding="utf8")
    obj = work / "meter.o"
    target.run(atl, "obj", "-runtime", runtime, obj, library)
    return obj


def compiler_meter(atl, source, work, target):
    meter = measured_runtime(atl, source, work, target)
    app = work / "compiler"
    shutil.copytree(source / "compiler", app)
    main = app / "main.atl"
    text = main.read_text(encoding="utf8")
    signature = "func main() Result<int32> {"
    main.write_text(
        text.replace(signature, """func report_requests() {
    println(os.monotonic_ns())
}

""" + signature + "\n    defer report_requests()"), encoding="utf8",
    )
    program = work / ("compiler-meter" + EXE)
    obj = work / "compiler.o"
    target.run(atl, "obj", app, obj)
    target.run(atl, "link", obj, meter, program)
    return program


def compiler_totals(atl, source, fixture, work, target):
    program = compiler_meter(atl, source, work, target)
    count, _ = target.run(program, "obj", fixture / "compiler", work / "output.o", fixture / "stdlib")
    return split(int(count))
