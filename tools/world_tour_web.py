"""Export the same Godot tour for a static host. Python 3.11+ and Godot 4.8."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __package__:
    from .world_tour_mobile_source import COURSES, REGIONS, TERRAIN
else:
    from world_tour_mobile_source import COURSES, REGIONS, TERRAIN

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tools/tour_web"
FONT = "NanumGothic-Bold.ttf"
WORKLETS = ("godot.audio.worklet.js", "godot.audio.position.worklet.js")


def owner(name):
    """Use the original resource path. Many regions share filenames."""
    parts = name.split("/")
    if parts[0] != "art" or parts[1] in ("guardians", "flight", "journey", "sun_drake.glb.import"):
        return "core"
    if len(parts) == 2:
        return "eldorado"
    if parts[1] == "cinder":
        return "lava"
    key = parts[2].split(".")[0] if parts[1] == "score" else parts[1]
    if key not in REGIONS:
        raise ValueError(f"No course assigned for {name}")
    return key


def import_owners(imports):
    result = {}
    for path, data in imports.items():
        refs = re.findall(r'^path(?:\.\w+)?="res://(\.godot/imported/[^"/]+)"', data.decode(), re.M)
        if not refs:
            raise ValueError(f"Missing import remap for {path}")
        for ref in refs:
            if result.setdefault(ref, owner(path)) != owner(path):
                raise ValueError(f"Shared resource needs an explicit owner: {ref}")
    return result


# The Compatibility renderer linearizes shader outputs before lighting. The
# tour uses linear colours, including HDR emission. Only transform the exported
# shader source. Leave normals, vertex masks, height fields and alpha alone.
TRANSFER = """
vec3 tour_srgb(vec3 c) {
    c = max(c, vec3(0.0));
    return mix(1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, 12.92 * c, lessThan(c, vec3(0.0031308)));
}
"""


def web_shader(source):
    transfer = TRANSFER
    # The original sky plate, leaf atlas, water reflection and masonry use
    # source_color. Other samplers (normals, height, roughness) contain data.
    for sampler in re.findall(r"uniform sampler2D (\w+)\s*:\s*source_color", source):
        transfer = TRANSFER + """
vec3 tour_linear(vec3 c) {
    return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}
"""
        sample = rf"(vec[34]\s+(\w+)\s*=\s*(?:texture(?:Lod)?|triplanar)\(\s*{sampler}\s*,[^;]+;)"
        source, count = re.subn(sample, r"\1" + "\n" + r"    \2.rgb = tour_linear(\2.rgb);", source)
        if not count:
            raise ValueError(f"Unknown source_color sampling pattern for {sampler}")
    entry = re.search(r"void\s+(sky|fragment)\s*\(\s*\)\s*\{", source)
    end = source.rfind("}")
    if not entry or end <= entry.end() or re.search(r"\bvoid\s+\w+\s*\(", source[entry.end():]):
        raise ValueError("Expected a final sky() or fragment() stage")
    outputs = ["COLOR"] if entry[1] == "sky" else ["ALBEDO"]
    if re.search(r"\bEMISSION\s*=", source):
        outputs.append("EMISSION")
    tail = "".join(f"\n    {name} = tour_srgb({name});" for name in outputs)
    return source[:entry.start()] + transfer + source[entry.start():end] + tail + "\n" + source[end:]


def plan(work):
    groups = {name: {} for name in ("core", *COURSES)}
    with ZipFile(work / "all.zip") as archive:
        names = set(archive.namelist())
        imports = {p: archive.read(p) for p in names if p.endswith(".import")}
        mapping = import_owners(imports)
        actual = {p for p in names if p.startswith(".godot/imported/")}
        if actual != mapping.keys() or not TERRAIN <= names:
            raise ValueError(f"Incomplete export: {(actual ^ mapping.keys()) | (TERRAIN - names)}")
        for name in sorted(names):
            destination = mapping[name] if name in mapping else owner(name)
            replacement = ""
            if name.endswith(".gdshader"):
                shader = work / "shaders" / name
                shader.parent.mkdir(parents=True, exist_ok=True)
                shader.write_text(web_shader(archive.read(name).decode()), encoding="utf-8", newline="\n")
                replacement = shader.as_posix()
            groups[destination][name] = replacement
    if not all(groups.values()) or "project.binary" not in groups["core"]:
        raise ValueError("Incomplete course list or missing project settings")
    groups["core"][FONT] = (SOURCE / FONT).as_posix()
    (work / "packs.json").write_text(json.dumps(groups), encoding="utf-8")


def run(godot, work, step, *args):
    log = work / f"{step}.log"
    with log.open("wb") as output:
        result = subprocess.run([godot, "--headless", "--audio-driver", "Dummy", "--single-threaded-scene",
                                 "--path", ROOT / "godot", *args], stdout=output, stderr=subprocess.STDOUT,
                                creationflags=0x08004000 if os.name == "nt" else 0, timeout=900)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    errors = [line for line in lines if "ERROR:" in line or "SCRIPT ERROR" in line]
    if result.returncode or errors:
        raise RuntimeError("\n".join(errors[:15] or lines[-15:]))
    print(step, "ok", flush=True)


def web_runtime(script):
    # Pages cannot set Content-Encoding for precompressed Wasm. Decompress
    # only the engine's own response, keeping streaming, retries and progress.
    original = 'preloader.loadPromise(`${loadPath}.wasm`, size, true)'
    if script.count(original) != 1:
        raise ValueError("Unexpected Godot web loader. Check the pinned template before upgrading.")
    return script.replace(original, 'preloader.loadPromise(`${loadPath}.wasm.bin`, size, true)'
                          '.then(r => new Response(r.body.pipeThrough(new DecompressionStream("gzip"))))')


def publish(work, template, out):
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(template) as engine:
        for filename in WORKLETS:
            engine.extract(filename, out)
        js = web_runtime(engine.read("godot.js").decode())
        (out / "godot.js").write_text(js, encoding="utf-8", newline="\n")
        wasm = gzip.compress(engine.read("godot.wasm"), compresslevel=6, mtime=0)
        (out / "godot.wasm.bin").write_bytes(wasm)
    binaries = {"godot.wasm.bin": hashlib.sha256(wasm).hexdigest()}
    packs = {}
    for name in ("core", *COURSES):
        data = (work / f"{name}.pck").read_bytes()
        packed = gzip.compress(data, compresslevel=4, mtime=0)
        digest = hashlib.sha256(packed).hexdigest()
        filename = f"{name}-{digest[:16]}.bin"
        (out / filename).write_bytes(packed)
        binaries[filename] = digest
        packs[name] = {"url": filename, "bytes": len(packed), "size": len(data)}
        print(name, len(packed), "bytes")
    publish_shell(out, packs, len(wasm), binaries)


def publish_shell(out, packs, wasm_size, binaries):
    for name in ("GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt", "OFL.txt"):
        shutil.copyfile(SOURCE / name, out / name)
    for course in COURSES:
        shutil.copyfile(ROOT / f"godot/art/journey/{course}.jpg", out / f"{course}.jpg")
    app = json.loads((SOURCE / "manifest.webmanifest").read_text(encoding="utf-8"))
    icons = [icon["src"] for icon in app["icons"]]
    for name in ("manifest.webmanifest", "apple-touch-icon.png", *icons):
        shutil.copyfile(SOURCE / name, out / name)
    manifest = {"packs": packs, "wasm": wasm_size, "engine": binaries["godot.wasm.bin"]}
    # Keep the recovery controls in the HTML even if a script request fails.
    html = (SOURCE / "index.html").read_text(encoding="utf-8")
    html = html.replace("__TOUR_STYLE__", (SOURCE / "play.css").read_text(encoding="utf-8"))
    html = html.replace("__TOUR_APP__", (SOURCE / "app.js").read_text(encoding="utf-8"))
    html = html.replace("__TOUR_BOOT__", (SOURCE / "play.js").read_text(encoding="utf-8"))

    # Hash the shell before embedding its own version. Pack URLs include content hashes.
    assets = ["godot.js", *WORKLETS, "manifest.webmanifest", "apple-touch-icon.png",
              *icons, *(f"{key}.jpg" for key in COURSES)]
    worker = (SOURCE / "sw.js").read_text(encoding="utf-8")
    digest = hashlib.sha256(worker.encode())
    digest.update(html.encode())
    digest.update(json.dumps(manifest).encode())
    for name in assets:
        digest.update((out / name).read_bytes())
    commit = os.environ.get("GITHUB_SHA", "").lower()
    version = commit[:7] if re.fullmatch(r"[0-9a-f]{40}", commit) else digest.hexdigest()[:7]
    manifest["version"] = version
    (out / "index.html").write_text(html.replace("__TOUR_MANIFEST__", json.dumps(manifest)),
                                    encoding="utf-8", newline="\n")

    # Keep the latest version outside the shell cache so older clients can discover it.
    (out / "version.json").write_text(json.dumps({"version": version}), encoding="utf-8")
    digest.update(version.encode())
    files = {"version": digest.hexdigest()[:16], "shell": ["index.html", *assets], "binaries": binaries}
    (out / "sw.js").write_text(worker.replace("self.__TOUR_FILES__", json.dumps(files), 1),
                               encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--template", type=Path, required=True, help="web_nothreads_release.zip")
    parser.add_argument("--out", type=Path, default=ROOT / "dist/play")
    args = parser.parse_args()
    godot = args.godot.resolve()
    with TemporaryDirectory(prefix="tour-web-") as temp:
        work = Path(temp).resolve()
        run(godot, work, "import", "--import")
        run(godot, work, "export", "--export-pack", "Web", work / "all.zip")
        plan(work)
        run(godot, work, "pack", "--script", SOURCE / "pack.gd", "--", work)
        publish(work, args.template, args.out)


if __name__ == "__main__":
    main()
