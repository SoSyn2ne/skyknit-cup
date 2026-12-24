"""Bound the memory pressure of one non-interactive Blender export (Windows)."""
import ctypes as c
from pathlib import Path
import re
import subprocess as sp
import sys
import time

REPO = Path(__file__).resolve().parents[1]
QA = REPO / "artifacts/grand-prix/world-tour/qa"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")


def available():
    status = (c.c_uint64 * 8)(64)
    if not c.windll.kernel32.GlobalMemoryStatusEx(status):
        raise c.WinError()
    # Windows retains a large file cache. If commit pressure has eased,
    # bound serial exports by commit headroom and a physical safety floor.
    if status[2] > 235*1048576 and status[4] > 2100*1048576:
        return status[4] // 1048576
    return min(status[2], status[4]) // 1048576


def peak_mb(handle):
    class Usage(c.Structure):
        _fields_ = [('size',c.c_ulong),('faults',c.c_ulong),
                    ('counts',c.c_size_t*9)]
    info = Usage()
    info.size = c.sizeof(info)
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(int(handle)),c.byref(info),info.size):
        return 0
    return info.counts[7] // 1048576


def export(model, part=""):
    if not re.fullmatch(r"[a-z]+_[a-z0-9_]+", model):
        raise ValueError("Expected an art script name")
    source = REPO / "tools/blender" / (model + ".py")
    if not source.is_file():
        raise FileNotFoundError(source)
    args = [str(BLENDER), "--background", "--factory-startup", "--disable-autoexec", "-noaudio", "--threads", "1",
            "--python-exit-code", "37", "--python", str(source)]
    if part:
        args += ["--", part]
    deadline = time.monotonic() + 240
    # Calibration from the serialized passes, with space for other applications.
    threshold = 850
    if model.startswith(("meadow_", "lantern_", "whale_")):
        threshold = 635
    elif model == "dunes_dhow":
        threshold = 505
    elif model == "dunes_audit":
        threshold = 565
    elif model in ("dunes_zenith", "dunes_caravan", "dunes_market"):
        threshold = 556
    elif model in ("dunes_windstone", "dunes_armillary"):
        threshold = 575
    elif model == "dunes_sphinx":
        threshold = 675
    elif model=="dunes_garden":
        threshold = 586
    elif model in ("dunes_library", "dunes_portal", "dunes_comet"):
        threshold = 566
    elif model == "dunes_erg":
        threshold = 628 if part == "erg" else 532
    while available() < threshold and time.monotonic() < deadline:
        time.sleep(3)
    if available() < threshold:
        sys.exit(f"Blender deferred at {available()} MiB free, needs {threshold}")
    mode = "ab" if part in ("ecliptic","erg","downs","basin") else "wb"
    with (QA / (model + ".log")).open(mode) as log, (QA / (model + ".log.err")).open(mode) as err:
        flags = sp.CREATE_NO_WINDOW | sp.BELOW_NORMAL_PRIORITY_CLASS
        minimum = start = available()
        proc = sp.Popen(args, cwd=REPO, creationflags=flags,
                        stdin=sp.DEVNULL, stdout=log, stderr=err)
        try:
            deadline = time.monotonic() + 240
            peak = 0
            while proc.poll() is None:
                peak = max(peak,peak_mb(proc._handle))
                minimum = min(minimum, available())
                if minimum < 280 or time.monotonic() > deadline:
                    sys.exit(f"Stopped {model} at {minimum} MiB (started with {start} MiB)")
                time.sleep(.045)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            print(f"{model} peak commit {peak} MiB")
        print(f"{model} minimum available {minimum} MiB (started with {start} MiB)")
        return proc.returncode


if __name__ == "__main__":
    model = sys.argv[1]
    stages = {"dunes_armillary": ["zodiac", "ecliptic"], "dunes_erg": ["sands", "erg"],
              "meadow_downs": ["weald", "downs"], "lantern_basin": ["karst", "basin"]}
    for part in stages.get(model, [""]):
        code = export(model, part)
        if code:
            sys.exit(code)
