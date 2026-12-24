"""Write local-only SteamPipe mappings for the verified World Tour ZIP.

VDF field definitions: https://partner.steamgames.com/doc/sdk/uploading
There is intentionally no upload operation or network client here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat


TOUR = Path(__file__).resolve().parents[1] / "artifacts/grand-prix/world-tour"
GENERATOR = "tools/steam_preview.py"
FILES = ("DragonRace.exe", "DragonRace.pck", "README-ko.md",
         "GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt")
MAGIC = {"DragonRace.exe": b"MZ", "DragonRace.pck": b"GDPC"}


def regular(path, directory=False):
    """Refuse redirection through junctions, links, or a differently cased name."""
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if (not expected(info.st_mode) or path.resolve() != path.absolute()
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or path.name not in {child.name for child in path.parent.iterdir()}):
        raise ValueError(f"Unexpected path {path}")
    return path


def fingerprint(path):
    regular(path)
    if path.name in MAGIC:
        magic = MAGIC[path.name]
        with path.open("rb") as source:
            if source.read(len(magic)) != magic:
                raise ValueError(f"Bad signature in {path.name}")
            source.seek(0)
            sha = hashlib.file_digest(source, "sha256")
    else:
        data = path.read_bytes()
        if not data.decode("utf-8-sig").strip() or b"\0" in data:
            raise ValueError(f"Expected a UTF-8 document in {path.name}")
        sha = hashlib.sha256(data)
    return dict(name=path.name, bytes=path.stat().st_size, sha256=sha.hexdigest())


def verified_files(root):
    regular(root, True)
    windows = regular(root / "Windows", True)
    logs = regular(root / "tests", True)
    token = regular(logs / "unpacked.txt").read_text(encoding="utf-8-sig").rstrip("\r\n")
    if not re.fullmatch("unpacked-[0-9a-f]{10}", token):
        raise ValueError("Missing valid unpacked ZIP proof from tools/world_tour_build.ps1 -Step Zip")
    unpacked = regular(root / token, True)
    files = []
    for name in FILES:
        item = fingerprint(windows / name)
        if item != fingerprint(unpacked / name):
            raise ValueError(f"Windows and unpacked ZIP disagree on {name}")
        files.append(item)
    return files


def mappings(app, depot, suffix, content):
    app_text = f'''// {GENERATOR}
"AppBuild"
{{
    "AppID" "{app}"
    "Desc" "Dragon Race - Windows x64 local preview"
    "Preview" "1"
    "ContentRoot" "{content}"
    "BuildOutput" ".\\preview-cache"
    "Depots"
    {{
        "{depot}" "depot_build.vdf{suffix}"
    }}
}}
'''
    entries = "".join(f'''    "FileMapping"
    {{
        "LocalPath" "{name}"
        "DepotPath" "."
        "Recursive" "0"
    }}
''' for name in FILES)
    depot_text = f'''// {GENERATOR}
"DepotBuild"
{{
    "DepotID" "{depot}"
{entries}}}
'''
    return app_text, depot_text


def instructions(template, files):
    mode = ("앱과 Windows 디포 번호가 없어 실행할 수 없는 .vdf.template 서식만 만들었습니다."
            if template else "실제 입력한 번호로 app_build.vdf와 depot_build.vdf를 만들었습니다.")
    return f"""<!-- {GENERATOR} -->
# 드래곤 레이스 Windows SteamPipe 미리보기

{mode}
이 도구는 로컬 파일만 만듭니다. Steam 계정 연결, 전송, 출시, 결제는 수행하지 않습니다.
앱 설정은 Preview 1로 고정되어 있습니다. SteamPipe로 실제 미리보기를 실행한 결과는 포함하지 않습니다.

## 같은 빌드로 다시 만들기

프로젝트 루트의 PowerShell에서 다음 명령으로 서식을 만듭니다.

~~~powershell
python -B tools/steam_preview.py
~~~

Steamworks에서 게임 App ID와 **Windows 콘텐츠용 Depot ID**를 확인한 후
아래 두 자리표시자를 각각 발급받은 십진수로 바꿉니다.

~~~powershell
python -B tools/steam_preview.py --app-id STEAM_APP_ID --depot-id STEAM_WINDOWS_DEPOT_ID
~~~

번호를 지정하면 SteamPipe/preview 아래에 두 VDF를 별도로 만듭니다.
파일을 옮기면 상대 경로가 바뀌므로 Windows 폴더와 SteamPipe 폴더의 위치를 유지하세요.
Windows 시작 파일은 DragonRace.exe이며 DragonRace.pck를 같은 위치에 둡니다.

## 검증한 파일

Windows 폴더와 마지막으로 ZIP을 푼 폴더의 크기와 SHA-256을 대조했습니다.
국문 안내와 라이선스 두 건은 UTF-8 디코딩도 확인했습니다.
inventory.json에 기록한 아래 {len(files)}개 파일만 디포 루트에 매핑합니다.

{chr(10).join("- " + f["name"] for f in files)}

게임을 바꾼 후에는 Windows 내보내기와 ZIP 검증을 먼저 마치고 미리보기 파일을 다시 생성하세요.
[Steamworks 공식 SteamPipe 문서](https://partner.steamgames.com/doc/sdk/uploading)
"""


def generate(root=TOUR, app_id=None, depot_id=None):
    template = app_id is None and depot_id is None
    if template:
        app_id, depot_id = "__STEAM_APP_ID__", "__STEAM_WINDOWS_DEPOT_ID__"
    else:
        for value in (app_id, depot_id):
            if not re.fullmatch("[1-9][0-9]{0,9}", str(value)) or int(value) > 4294967295:
                raise ValueError("Provide both IDs as positive decimal integers, or neither")
        if int(app_id) == 480:
            raise ValueError("Use the game's own App ID")
    files = verified_files(root)
    out = root / "SteamPipe"
    out.mkdir(exist_ok=True)
    regular(out, True)
    if not template:
        out = out / "preview"
        out.mkdir(exist_ok=True)
        regular(out, True)
    suffix = ".template" if template else ""
    content = r"..\Windows" if template else r"..\..\Windows"
    app, depot = mappings(app_id, depot_id, suffix, content)
    inventory = {"generated_by": GENERATOR, "mode": "template" if template else "preview",
                 "content_root": content, "files": files}
    outputs = {
        out / ("app_build.vdf"+suffix): app,
        out / ("depot_build.vdf"+suffix): depot,
        out / "inventory.json": json.dumps(inventory, ensure_ascii=False, indent=2)+"\n",
        out / "README-ko.md": instructions(template, files),
    }
    # Validate all destinations before writing, including links to missing files.
    for path in outputs:
        if path.exists() or path.is_symlink():
            regular(path)
            with path.open("rb") as old:
                if path.stat().st_nlink != 1 or GENERATOR.encode() not in old.read(100):
                    raise ValueError(f"Will not overwrite unrelated file {path}")
    for path, body in outputs.items():
        path.write_bytes(body.encode("utf-8"))
        if path.read_bytes().decode("utf-8") != body:
            raise OSError(f"Failed UTF-8 round trip on {path}")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app-id")
    parser.add_argument("--depot-id")
    args = parser.parse_args()
    try:
        folder = generate(TOUR, args.app_id, args.depot_id)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"PASS verified {len(FILES)} Windows files and wrote local mappings to {folder}")
