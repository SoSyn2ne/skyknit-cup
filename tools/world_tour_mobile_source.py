"""Build the portable, unsigned Godot source kit. No SDK or account required."""
from configparser import ConfigParser, Error as ConfigError
import hashlib
from pathlib import Path
import re
import stat
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED


REPO = Path(__file__).resolve().parents[1]
KIT = "DragonRace-iOS-Source"
STAMP = b"Dragon Race / portable Godot 4.8 iOS source"
REGIONS = ("frost", "fjord", "forest", "falls", "dunes", "meadow", "lantern", "whale", "coral", "clockwork")
COURSES = ("eldorado", "lava", *REGIONS)
GUARDIANS = ("sunrise-dragon", "ember-phoenix", "storm-white-tiger", "azure-dragon")
LICENSES = ("GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt")
TERRAIN = {"art/"+key+".bin" for key in (
    "cinder/currents", "cinder/relief", "dunes/erg", "dunes/sands", "falls/canyon", "falls/rim",
    "fjord/coast", "forest/hills", "forest/valley", "frost/basin", "lantern/basin",
    "lantern/karst", "meadow/downs", "meadow/weald")}
# These names are assembled at runtime and escape the literal res:// checks.
FLIGHT_AUDIO = {
    *(f"art/flight/{s}.ogg" for s in (*COURSES, "breeze", "rush", "buffet", "spray")),
    *(f"art/flight/{s}.wav" for s in ("count", "go", "boost", "gate", "bead", "charge",
                                    "brake", "lap", "finish", "fold", "latch")),
    *(f"art/flight/{s}.wav" for animal in ("dragon", "phoenix", "tiger", "azure")
      for s in (animal+"_a", animal+"_b", "call_"+animal)),
}
REQUIRED = {
    *FLIGHT_AUDIO,
    "project.godot", "export_presets.cfg", "main.tscn", "README.md", "MOBILE-ko.md",
    "default_bus_layout.tres", "tour/flight_audio.gd", "tour/sound_locations.gd",
    "flight.gd", "hud.gd", "lap_probe.gd", "course.gd", "route.gd", "landscape.gd",
    "tour/catalog.gd", "tour/guardian.gd", "tour/victory.gd", "tour/profile.gd",
    "cinder/kingdom.gd", "cinder/path.gd", "regions/realm.gd", "regions/relief.gd",
    "art/sun_drake.glb", "art/guardians/phoenix.glb", "art/guardians/tiger.glb", "art/guardians/azure_dragon.glb",
    "art/whale/whale.glb", "art/lantern/dragon.glb", "art/sunrise.ogg", "art/cinder/fireflight.ogg",
    *TERRAIN, *(f"art/journey/{c}.jpg" for c in COURSES), *(f"art/score/{c}.ogg" for c in REGIONS),
    *(f"regions/{c}/{name}.gd" for c in REGIONS for name in ("path","world")),
}
SCRIPTS = {".gd", ".gdshader"}
MEDIA = {".wav": b"RIFF", ".glb": b"glTF", ".ogg": b"OggS", ".jpg": b"\xff\xd8\xff",
         ".jpeg": b"\xff\xd8\xff", ".png": b"\x89PNG\r\n\x1a\n"}
EXCLUDE = {"tests", "tools", "logs", "saves", "cache", "build", "builds", "temp", "credentials",
           "exports", "output", "private", "keystores", "backup", "backups"}


def reject_link(path):
    data = path.lstat()
    if stat.S_ISLNK(data.st_mode) or getattr(data, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Linked input or destination is not allowed: {path.name}")
    return data


def folder(parent, name, create=False):
    path = parent / name
    if create:
        path.mkdir(exist_ok=True)
    if not stat.S_ISDIR(reject_link(path).st_mode):
        raise ValueError(f"Expected a directory: {name}")
    return path


def sources(game, current):
    for path in current.iterdir():
        info = reject_link(path)
        if (path.name.startswith(".") or path.name.casefold() in EXCLUDE
                or getattr(info,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_HIDDEN):
            continue
        rel = path.relative_to(game)
        art = rel.parts[0] == "art"
        if stat.S_ISDIR(info.st_mode):
            if rel.parts[0] in {"art", "regions", "tour", "cinder", "mobile"}:
                yield from sources(game, path)
            continue
        key = rel.as_posix()
        if key in ("art/dragon.glb", "art/dragon.glb.import"):
            continue
        base = rel.with_suffix("") if rel.suffix in (".import",".uid") else rel
        if art:
            include = key in TERRAIN or (base.suffix in MEDIA and rel.suffix!=".uid")
        else:
            include = (key in REQUIRED or rel.suffix==".tscn" or
                       (base.suffix in SCRIPTS and rel.suffix!=".import"))
        if include:
            if not stat.S_ISREG(info.st_mode) or not info.st_size:
                raise ValueError(f"Invalid or empty source: {key}")
            if any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*",s) or s.endswith(".") or
                   re.fullmatch(r"(?i)con|prn|aux|nul|com[0-9]|lpt[0-9]",s.split(".")[0])
                   for s in rel.parts):
                raise ValueError("Unsafe source path")
            yield key,path


def text(path):
    body = path.read_bytes().decode("utf-8-sig")
    if not body.strip() or "\0" in body:
        raise ValueError(f"Invalid text: {path.name}")
    return body


def check_presets(body):
    # Godot keeps signing data in .godot/export_credentials.cfg. Do not
    # accept a project that also embeds local signing material in a preset.
    config = ConfigParser(interpolation=None, delimiters=("=",))
    try:
        config.read_string(body)
    except ConfigError:
        raise ValueError("Malformed export presets") from None
    if config.defaults():
        raise ValueError("Unexpected preset defaults")
    for section in config.sections():
        if not re.fullmatch(r"preset\.[0-9]+(?:\.options)?",section):
            raise ValueError("Unexpected preset section")
        for key,value in config.items(section):
            if section=="preset.2.options" and key=="application/app_store_team_id" and value=='""':
                continue
            if (re.search(r"team.id|password|passphrase|token|secret|keychain|keystore|credential|identity|"
                          r"private.key|api.key|certificate|provisioning|codesign|ssh.remote",key)
                    or re.search(r'(?i)(?<![a-z0-9])[a-z]:[\\/]|"[/~\\]|\.p12|\.pfx|\.mobileprovision|'
                                 r'\.jks|-----BEGIN',value)):
                raise ValueError(f"Remove local signing or machine-specific option {key}")
    if not config.has_section("preset.2") or not config.has_section("preset.2.options"):
        raise ValueError("Missing iOS preset")
    ios,opts = config["preset.2"],config["preset.2.options"]
    if (ios.get("name")!='"iOS"' or ios.get("platform")!='"iOS"'
            or opts.get("application/app_store_team_id")!='""'
            or opts.get("application/bundle_identifier")!='"com.skyknit.dragonrace"'):
        raise ValueError("Expected the unsigned Dragon Race iOS preset")


def project(repo):
    files = dict(sources(folder(repo,"godot"),repo/"godot"))
    if len({k.casefold() for k in files})!=len(files):
        raise ValueError("Case collision in project paths")
    missing = REQUIRED-files.keys()
    if missing:
        raise ValueError("Missing required inputs: "+", ".join(sorted(missing)[:5]))
    check_presets(text(files["export_presets.cfg"]))
    settings = text(files["project.godot"])
    if '"4.8"' not in settings or 'run/main_scene="res://main.tscn"' not in settings:
        raise ValueError("Expected Godot 4.8 main.tscn")
    for name,path in files.items():
        ext = path.suffix
        if ext in MEDIA:
            with path.open("rb") as source:
                if source.read(len(MEDIA[ext]))!=MEDIA[ext]:
                    raise ValueError(f"Invalid asset header: {name}")
            if name+".import" not in files:
                raise ValueError(f"Missing import sidecar: {name}")
        elif ext!=".bin":
            body = text(path)
            if ext==".import":
                original = name.removesuffix(".import")
                if original not in files or f'source_file="res://{original}"' not in body.splitlines():
                    raise ValueError(f"Unpaired importer: {name}")
            if ext==".uid" and (name[:-4] not in files or not re.fullmatch("uid://[a-z0-9]+",body.strip())):
                raise ValueError(f"Unpaired UID: {name}")
            if ext in SCRIPTS and name+".uid" not in files:
                raise ValueError(f"Missing script UID: {name}")
            if ext in SCRIPTS or ext in {".tscn",".godot",".cfg"}:
                # Skip format strings, but check every complete literal with exact case.
                for ref in re.findall(r'''["']res://([a-zA-Z0-9./_-]+\.[a-zA-Z0-9]+)["']''',body):
                    if ref not in files:
                        raise ValueError(f"Missing reference from {name}: {ref}")
    return {"godot/"+k:v for k,v in files.items()}


GUIDE = """# 드래곤 레이스 iOS용 소스

이 ZIP은 Mac에서 열 수 있는 Godot 프로젝트입니다. 설치용 IPA는 포함하지 않습니다.
기기 서명, iPhone 실기 시험, TestFlight 또는 App Store 등록은 아직 수행하지 않았습니다.

1. macOS에서 ZIP 전체를 쓰기 가능한 폴더에 풀고 Xcode와 iOS 빌드 환경을 준비합니다.
2. Godot 4.8 표준판과 같은 버전의 내보내기 템플릿을 설치합니다.
3. Godot 프로젝트 관리자에서 `godot/project.godot`을 가져옵니다. 리소스 가져오기가 끝날 때까지 기다립니다.
4. 프로젝트 내보내기에서 iOS 프리셋을 선택합니다. `com.skyknit.dragonrace`를 본인 팀에 등록된
   고유한 Bundle Identifier로 교체하고 비어 있는 App Store Team ID에 해당 팀 번호를 입력합니다.
5. 프로젝트 폴더 바깥에 새 빈 폴더를 만든 후 Xcode 프로젝트를 내보냅니다.
   생성된 `.xcodeproj`를 Xcode로 엽니다.
6. 앱 타깃의 Signing & Capabilities에서 같은 팀과 Bundle Identifier를 확인합니다.
   자동 서명을 사용하거나 개발용 인증서와 기기에 맞는 프로비저닝 프로파일을 설정합니다.
   테스트용 iPhone을 빌드 대상으로 선택하고 실행합니다.

조작법은 [모바일 가이드](godot/MOBILE-ko.md)에 있습니다. 저장과 고스트는 기기별 로컬 데이터입니다.
Windows와 Android의 저장 기록은 이 ZIP에 포함되지 않으며 자동 동기화되지 않습니다.
서명 키와 프로파일은 본인 Mac에서 관리하세요.

[Godot iOS 내보내기 안내](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html)

[Godot 라이선스](GODOT-LICENSE.txt) · [저작권 고지](GODOT-COPYRIGHT.txt)
""".encode("utf-8")


def build(repo=REPO):
    files = project(repo)
    artifacts = folder(repo,"artifacts")
    licenses = folder(folder(artifacts,"godot48"),"templates")
    for name in LICENSES:
        path = licenses/name
        if not stat.S_ISREG(reject_link(path).st_mode):
            raise ValueError(f"Invalid notice {name}")
        text(path)
        files[name] = path
    destination = artifacts
    for part in ("grand-prix","world-tour","Mobile"):
        destination = folder(destination,part,create=True)
    output = destination/(KIT+".zip")
    if output.exists() or output.is_symlink():
        reject_link(output)
        with ZipFile(output) as old:
            if old.comment!=STAMP:
                raise ValueError("Refusing to replace an unrelated archive")
    # Keep the previous valid kit intact until every member passes CRC and
    # an independent SHA-256 comparison with its unfrozen source on disk.
    with NamedTemporaryFile(dir=destination,suffix=".partial",delete=False) as f:
        tmp = Path(f.name)
    try:
        with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=4) as z:
            z.comment = STAMP
            z.writestr(KIT+"/README-ko.md",GUIDE)
            for name,path in sorted(files.items()):
                method = ZIP_STORED if path.suffix in {".ogg",".jpg",".jpeg",".png"} else ZIP_DEFLATED
                z.write(path,KIT+"/"+name,compress_type=method)
        with ZipFile(tmp) as z:
            if z.namelist()!=[KIT+"/README-ko.md",*(KIT+"/"+n for n in sorted(files))]:
                raise ValueError("Unexpected ZIP inventory")
            if z.read(KIT+"/README-ko.md")!=GUIDE:
                raise ValueError("Source guide differs")
            for name,path in files.items():
                with z.open(KIT+"/"+name) as item,path.open("rb") as src:
                    if hashlib.file_digest(item,"sha256").digest()!=hashlib.file_digest(src,"sha256").digest():
                        raise ValueError(f"ZIP contents differ for {name}")
        tmp.replace(output)
    finally:
        tmp.unlink(missing_ok=True)
    return output


if __name__=="__main__":
    archive = build()
    with ZipFile(archive) as pkg,archive.open("rb") as data:
        print("PASS iOS source kit",archive.name,"files",len(pkg.namelist()),
              "bytes",archive.stat().st_size,"SHA256",hashlib.file_digest(data,"sha256").hexdigest())
