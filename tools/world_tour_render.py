"""Run Godot on a private, non-input Win32 desktop. No interactive fallback.

Example: python tools/world_tour_render.py shots frost-pass --course frost --packed
Add --dry-run to inspect the command without touching files, Win32 or the GPU.
Only the game records its own viewport. No desktop capture or input injection.
"""
import argparse
import ctypes as c
from ctypes import wintypes as w
from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

if __package__:
    from .world_tour_mobile_source import COURSES, GUARDIANS
else:
    from world_tour_mobile_source import COURSES, GUARDIANS

REPO = Path(__file__).resolve().parents[1]
TOUR = REPO / "artifacts/grand-prix/world-tour"
EDITOR = REPO / "artifacts/godot48/Godot_v4.8-stable_win64.exe"
SCRIPT = REPO / "tools/tour_take.gd"
ACTIONS = ("shots", "series", "menu", "movie", "benchmark", "profile", "character", "probe", "capture", "postcard", "board")


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=ACTIONS)
    p.add_argument("label", help="Directory name under world-tour/renders")
    p.add_argument("--course", choices=COURSES, default="frost")
    p.add_argument("--guardian", choices=GUARDIANS, default="sunrise-dragon")
    p.add_argument("--scenario")
    p.add_argument("--size", default="1280x720")
    p.add_argument("--packed", action="store_true")
    p.add_argument("--unpacked", action="store_true",
                   help="Test the isolated copy just extracted and hash checked by world_tour_build")
    p.add_argument("--timeout", type=int, default=180, help="Seconds before terminating this render")
    p.add_argument("--angle", action="store_true", help="ANGLE/D3D11 compatibility backend for the staged view")
    p.add_argument("--staged", action="store_true", help="Use the local GLTFDocument scene preview, with --draft only")
    p.add_argument("--draft", action="store_true", help="Low-memory layout preview only, not a release check")
    p.add_argument("--d3d12", action="store_true", help="Use Windows Direct3D 12 in Forward+ for a driver cross-check")
    p.add_argument("--phone", action="store_true", help="Simulate handheld input using the Mobile renderer on the private GPU")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    if args.phone and (args.d3d12 or args.draft or args.angle or args.action in ("profile", "board")):
        p.error("The mobile preview requires a Vulkan game viewport")
    if args.d3d12 and (args.draft or args.packed or args.unpacked or args.action == "profile"):
        p.error("Direct3D checks are limited to Forward+ scenes in the source project")
    if args.draft and (args.action not in ("series", "shots") or args.unpacked or args.packed):
        p.error("Use --draft only for previewing source shots or series")
    if args.angle and not args.staged:
        p.error("Use ANGLE only with the staged preview")
    if args.staged and not args.draft:
        p.error("--staged is only available for an explicit layout preview")
    if args.unpacked:
        args.packed = True
    for name in (args.label, args.scenario):
        if name is not None and not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,79}", name):
            p.error("Use only letters, digits, underscores and hyphens in labels and scenarios")
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", args.label, re.I):
        p.error("Reserved Windows device name")
    dims = re.fullmatch(r"([1-9][0-9]{2,3})x([1-9][0-9]{2,3})", args.size)
    if not dims or max(map(int, dims.groups())) > 4096:
        p.error("Use a resolution such as 1280x720, up to 4096 pixels per side")
    if not 1 <= args.timeout <= 86400:
        p.error("Timeout must be between 1 and 86400 seconds")
    return args


@dataclass
class Command:
    argv: list[str]
    cwd: Path
    output: Path
    log: Path


def build_command(args):
    out = TOUR / "renders" / args.label
    log = out / (args.action + ".log")
    project = TOUR / "Windows" if args.packed else REPO / "godot"
    if args.staged:
        project = TOUR / "qa" / ("preview-" + args.course)
        if project.resolve() != project:
            raise ValueError("Unexpected staging location")
    if args.unpacked:
        name = (TOUR / "tests" / "unpacked.txt").read_text(encoding="utf-8").strip()
        if not re.fullmatch(r"unpacked-[0-9a-f]{10}", name):
            raise ValueError("Invalid unpacked folder")
        project = TOUR / name
        if project.resolve() != project:
            raise ValueError("Unexpected unpacked location")
    builtin = args.action in ("capture", "benchmark")
    packed_exe = builtin and args.packed
    argv = [str(project / "DragonRace.exe" if packed_exe else EDITOR)]
    if not packed_exe:
        argv += ["--path", str(project), "--disable-crash-handler",
                 "--single-threaded-scene"]
        if args.action in ("profile", "board") or args.draft:
            # A CanvasItem chart or an explicit first pass to check placement only.
            argv += ["--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3_angle" if args.angle else "opengl3"]
        else:
            argv += ["--rendering-driver", "d3d12" if args.d3d12 else "vulkan"]
        if args.packed:
            argv += ["--main-pack", str(project / "DragonRace.pck")]
    if args.phone:
        argv += ["--rendering-method", "mobile"]
    argv += ["--audio-driver", "Dummy", "--log-file", str(log), "--resolution", args.size,
             "--disable-vsync", "--quit-after", "11000"]
    if args.action != "benchmark":
        argv += ["--fixed-fps", "60" if builtin else "30", "--max-fps", "50"]
    if builtin:
        argv += ["--", "--" + args.action, str(out)]
    else:
        argv += ["--script", str(SCRIPT), "--", str(out), args.action]
    argv += ["--course", args.course, "--guardian", args.guardian]
    if args.phone:
        argv += ["--phone"]
    if args.scenario:
        argv += ["--scenario", args.scenario]
    if args.action == "board":
        # The desktop work area may clamp the window below the requested image size.
        argv += ["--board-size", args.size]
    return Command(argv, project, out, log)


class Startup(c.Structure):
    # STARTUPINFOW, including the explicit desktop and hidden-window fields.
    _fields_ = [
        ("cb", w.DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR),
        *[(k, w.DWORD) for k in ("x", "y", "width", "height", "cols", "rows", "fill", "flags")],
        ("show", w.WORD), ("length", w.WORD), ("data", w.LPVOID),
        ("stdin", w.HANDLE), ("stdout", w.HANDLE), ("stderr", w.HANDLE),
    ]


class Process(c.Structure):
    _fields_ = [("proc", w.HANDLE), ("thread", w.HANDLE), ("pid", w.DWORD), ("tid", w.DWORD)]


def bind(func, result, *params):
    func.restype = result
    func.argtypes = params
    return func


class Win32:
    def __init__(self):
        u = c.WinDLL("user32", use_last_error=True)
        k = c.WinDLL("kernel32", use_last_error=True)
        self.create = bind(u.CreateDesktopW, w.HANDLE, w.LPCWSTR, w.LPCWSTR, w.LPVOID,
                           w.DWORD, w.DWORD, w.LPVOID)
        self.info = bind(u.GetUserObjectInformationW, w.BOOL, w.HANDLE, c.c_int, w.LPVOID,
                         w.DWORD, c.POINTER(w.DWORD))
        self.close_desktop = bind(u.CloseDesktop, w.BOOL, w.HANDLE)
        self.launch = bind(k.CreateProcessW, w.BOOL, w.LPCWSTR, w.LPWSTR, w.LPVOID, w.LPVOID,
                           w.BOOL, w.DWORD, w.LPVOID, w.LPCWSTR, c.POINTER(Startup), c.POINTER(Process))
        self._wait = bind(k.WaitForSingleObject, w.DWORD, w.HANDLE, w.DWORD)
        self.memory = bind(k.GlobalMemoryStatusEx, w.BOOL, w.LPVOID)
        self.exit_code = bind(k.GetExitCodeProcess, w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
        self.release = bind(k.CloseHandle, w.BOOL, w.HANDLE)
        self.stop = bind(k.TerminateProcess, w.BOOL, w.HANDLE, w.UINT)

    def wait(self, process, timeout_ms):
        # Back off only our own renderer if the system is running out of commit.
        # Never trim or inspect another process, or change global settings.
        remaining = timeout_ms
        minimum = None
        status = (c.c_uint64 * 8)(64)
        while remaining > 0:
            step = min(36, remaining)
            result = self._wait(process, step)
            if result != 258:
                if minimum is not None:
                    print(f"Lowest available commit {minimum} MiB")
                return result
            remaining -= step
            if self.memory(c.byref(status)):
                free = int(status[4] / 1048576)
                minimum = free if minimum is None else min(free, minimum)
                if free < 270:
                    print(f"Low available commit {free} MiB")
                    return 2001
        return 258


def run_isolated(cmd, timeout, win):
    name = "WorldTour_" + uuid.uuid4().hex
    # DESKTOP_CREATEWINDOW, CREATEMENU, READOBJECTS, WRITEOBJECTS and ENUMERATE.
    # No DESKTOP_SWITCHDESKTOP right.
    desktop = win.create(name, None, None, 0, 0xC7, None)
    if not desktop:
        raise c.WinError(c.get_last_error())
    try:
        live = w.BOOL(True)
        if not win.info(desktop, 6, c.byref(live), c.sizeof(live), None) or live.value:  # UOI_IO
            raise RuntimeError("Cannot verify a non-input desktop, refusing to start Godot")
        si = Startup()
        si.cb, si.desktop = c.sizeof(si), name
        si.flags, si.show = 1, 0  # STARTF_USESHOWWINDOW, SW_HIDE
        pi = Process()
        line = c.create_unicode_buffer(subprocess.list2cmdline(cmd.argv))
        env = os.environ.copy()
        for key in ("APPDATA", "LOCALAPPDATA", "TEMP", "TMP"):
            env[key] = str(cmd.output / ".private")
        block = c.create_unicode_buffer("\0".join(k + "=" + env[k] for k in sorted(env)) + "\0")
        # CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS | CREATE_UNICODE_ENVIRONMENT
        if not win.launch(cmd.argv[0], line, None, None, False, 0x08004400, block, str(cmd.cwd),
                          c.byref(si), c.byref(pi)):
            raise c.WinError(c.get_last_error())
        win.release(pi.thread)
        try:
            print(f"Godot private render, input desktop=false, audio=Dummy, pid={pi.pid}", flush=True)
            status = win.wait(pi.proc, timeout * 1000)
            if status != 0:
                win.stop(pi.proc, 2)
                win.wait(pi.proc, 3000)
                if status == 2001:
                    raise MemoryError("Render stopped early to leave commit space for other applications")
                if status == 258:
                    raise TimeoutError(f"Render timed out after {timeout}s")
                raise RuntimeError(f"WaitForSingleObject failed ({status})")
            code = w.DWORD()
            if not win.exit_code(pi.proc, c.byref(code)):
                raise c.WinError(c.get_last_error())
            return code.value
        finally:
            win.release(pi.proc)
    finally:
        win.close_desktop(desktop)


def check_result(code, text):
    errors = [s for s in text.splitlines() if re.search(
        r"ERROR:|WARNING:|FATAL:|\bFAILED\b|Assertion failed", s, re.I)]
    if code or errors or not re.search(r"^(PASS|COMPLETE)\b", text, re.M):
        excerpt = "\n".join(errors[:6] or text.splitlines()[-5:])[:1200]
        raise RuntimeError(f"Render failed (exit {code}) or missing PASS/COMPLETE\n{excerpt}")


def main(argv=None):
    args = parse_args(argv)
    cmd = build_command(args)
    if args.dry_run:
        print("cwd", cmd.cwd)
        print(subprocess.list2cmdline(cmd.argv))
        return
    if sys.platform != "win32":
        raise RuntimeError("Private desktop rendering requires Windows")
    required = [Path(cmd.argv[0]), cmd.cwd / ("DragonRace.pck" if args.packed else "project.godot")]
    if "--script" in cmd.argv:
        required.append(SCRIPT)
    for path in required:
        if not path.is_file():
            raise FileNotFoundError(path)
    state = cmd.output / ".private"
    for path in (state, cmd.log):
        if path.resolve() != path:
            raise RuntimeError(f"Refusing a redirected output path: {path}")
    state.mkdir(parents=True, exist_ok=True)
    cmd.log.write_text("", encoding="utf-8")  # Never accept a previous run's success marker.
    win = Win32()
    if args.staged:
        status = (c.c_uint64 * 8)(64)
        until = time.monotonic() + 145
        while True:
            if not win.memory(c.byref(status)):
                raise c.WinError(c.get_last_error())
            room = min(status[2],status[4]) // 1048576
            if room >= (892 if args.angle else 950):
                print(f"Starting preview with {room} MiB available", flush=True)
                break
            if time.monotonic() >= until:
                raise MemoryError(f"Preview deferred at {room} MiB")
            time.sleep(2)
    code = run_isolated(cmd, args.timeout, win)
    log = cmd.log.read_text(encoding="utf-8", errors="replace")
    check_result(code, log)
    print("\n".join(log.splitlines()[-4:])[:1000])


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, MemoryError) as error:
        sys.exit(str(error))
