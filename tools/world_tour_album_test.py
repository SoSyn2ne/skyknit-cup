"""Exercise the local, offline video album in a muted, separate browser process."""
import os
import shutil

from world_tour_render import COURSES, REPO, TOUR, Command, Win32, run_isolated


def main():
    folder = TOUR / "qa" / "album"
    page = TOUR / "세계여행.html"
    script = REPO / "tools/world_tour_album_test.mjs"
    log = folder / "check.log"
    node = shutil.which("node.exe")
    if os.name != "nt" or not node or not page.is_file() or not script.is_file():
        raise RuntimeError("Requires local Node, Windows, and the generated tour album")
    if folder.resolve() != folder or (folder / ".private").resolve() != folder / ".private":
        raise ValueError("Unexpected test path")
    (folder / ".private").mkdir(exist_ok=True, parents=True)
    command = Command([node, str(script)], REPO, folder, log)
    code = run_isolated(command, 160, Win32())
    report = log.read_text(encoding="utf-8") if log.is_file() else ""
    if code or f"PASS {len(COURSES)} videos," not in report:
        raise RuntimeError(f"Album test {code}: "+report[-1300:])
    print(report.splitlines()[-1])


if __name__ == "__main__":
    main()
