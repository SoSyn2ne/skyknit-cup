"""Assemble the Korean evidence index from the measured release, never from estimates."""
from pathlib import Path
import json
import hashlib
import re
import subprocess
import zipfile

if __package__:
    from .world_tour_mobile_source import COURSES, GUARDIANS
else:
    from world_tour_mobile_source import COURSES, GUARDIANS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/grand-prix/world-tour"
TESTS = OUT / "tests"
MEDIA = OUT / "media"
IDS = list(COURSES)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_flights(item, runs, proof):
    key = item["id"]
    expected = ["same"]*len(GUARDIANS) + ["three", "keyboard", "tour"]
    check([r["mode"] for r in runs] == expected, key+" controls")
    *trials, three, pulses, tour = runs
    check(tuple(r["avatar"] for r in trials) == GUARDIANS, key+" roster")
    free = trials[0]
    check(all(free["seconds"] == r["seconds"] and free["splits"] == r["splits"]
              for r in trials[1:]), key+" equal input")
    for sample in runs:
        laps = 3 if sample is three else 1
        check(sample["id"] == key and sample["laps"] == laps and sample["recoveries"] == 0, key+" recovery")
        check(sample["gates"] == len(item["gates"])*laps, key+" gate order")
        check(len(sample["splits"]) == len(item["zone_names"])*laps, key+" splits")
        check(sample["bits"] == (7 if sample is tour else 0), key+" awards")
        check(sample["wind"] == int(sample is tour), key+" wind")
    target = item["challenge"]["target"]
    check(tour["seconds"] <= target < free["seconds"] and pulses["pulses"]>20, key+" pacing")
    if key not in ["eldorado","lava"]:
        check(3000 <= item["length_m"] <= 4050 and 12<=len(item["gates"])<=18, key+" course distance")
        check(80 <= free["seconds"] <= 110, key+" standard time")
    check(f"PASS steering required {key}" in proof and f"PASS {key} {len(runs)} full gameplay runs" in proof,
          key+" neutral")
    check(not re.search("ERROR:|WARNING:|FAILED|Assertion failed", proof), key+" flight log")
    return free, three, pulses, tour


def report_rows():
    metadata = read(TESTS / "course-data.json")
    check([row["id"] for row in metadata] == IDS, "Course order")
    output = []
    for item in metadata:
        key = item["id"]
        runs = read(TESTS / f"flight-{key}.json")
        proof = (TESTS / f"region_test-{key}.log").read_text(encoding="utf-8-sig")
        free, three, pulses, tour = verify_flights(item, runs, proof)
        target = item["challenge"]["target"]
        flight = OUT/"renders"/("release-"+key)
        bench = read(flight/"benchmark.json")
        check(bench["course"]==key and bench["gates"]==len(item["gates"]), key+" shipped gates")
        check("1920" in bench["resolution"] and "1080" in bench["resolution"] and not bench["recoveries"],key+" resolution")
        check(bench["physics_steps_per_frame"]==3 and bench["overall"]["frames"]>=1100, key+" measurements")
        check([r["name"] for r in bench["sections"]]==item["zone_names"],key+" zones")
        check(all(v["fps"]>0 and v["avg_ms"]>0 and v["p99_ms"]>=v["p95_ms"]>0 for v in [bench["overall"]]+bench["sections"]),key+" frame time")
        for action in ["capture","benchmark"]:
            log=(flight/(action+".log")).read_text(encoding="utf-8-sig")
            check(f"COMPLETE --{action}" in log and not re.search("ERROR:|WARNING:|FAILED|Assertion failed",log), key+" "+action)
        pictures = list(flight.glob("*.png"))
        for n in range(len(item["zone_names"])+2):
            check(any(x.name==f"{n:02}.png" for x in pictures),key+" absent photo "+str(n))
        folder = MEDIA / key
        video = read(folder/"video-check.json")
        check(not video["longest_blank_frames"] and not video["silent_half_seconds"] and video["frames"]>1800, key+" video quality")
        file = folder/(key+".mp4")
        probe = subprocess.run(["ffprobe","-v","error","-show_entries",
            "stream=codec_name,width,height,avg_frame_rate,nb_frames,sample_rate,channels","-of","json",str(file)],
            check=True,capture_output=True,text=True)
        streams=json.loads(probe.stdout)["streams"]
        v, a = streams
        check(v["codec_name"]=="h264" and v["avg_frame_rate"]=="30/1" and v["width"]>=1280 and v["height"]>=720,key+" film")
        check(int(v["nb_frames"])==video["frames"] and a["codec_name"]=="aac" and a["channels"]==2,key+" A/V")
        for name in ["flight.jpg",key+"-route.png"]:
            check((folder/name).stat().st_size>8000,key+" "+name)
        output.append(dict(key=key, label=item["name"], metres=item["length_m"], gates=len(item["gates"]),
            one=free["seconds"], three=three["seconds"], keys=pulses["seconds"], presses=pulses["pulses"],
            skill=tour["seconds"], target=target, challenge=item["challenge"]["challenge"],
            stars=tour["bits"].bit_count(), refills=tour["wind"], slowest=max(bench["sections"],key=lambda s:s["avg_ms"]),
            timing=bench["overall"], device=bench["device"], frames=video["frames"], width=v["width"],height=v["height"],
            movie_sha256=digest(file)))
    return output


def verify_package():
    zip_path=OUT/"DragonRace-WorldTour-Windows-x64.zip"
    folder = (TESTS/"unpacked.txt").read_text(encoding="utf-8-sig").strip()
    check(re.fullmatch("unpacked-[0-9a-f]{10}",folder), "Unexpected ZIP evidence folder")
    expected = ["DragonRace.exe","DragonRace.pck","README-ko.md","GODOT-LICENSE.txt","GODOT-COPYRIGHT.txt"]
    with zipfile.ZipFile(zip_path) as archive:
        check(sorted(archive.namelist())==sorted(expected),"Package inventory")
        check(archive.testzip() is None, "Corrupted ZIP")
    for f in expected:
        check(digest(OUT/folder/f)==digest(OUT/"Windows"/f),f+" changed since ZIP")
    return dict(directory=folder,sha256=digest(zip_path),size=zip_path.stat().st_size)
def verify_journeys():
    """Link the verify logs and the original full laps with the same run ID."""
    scores = list(range(3, 3*len(IDS)+1, 3))
    # Each full lap earns three stars. Only the lap crossing a tier pays out.
    gear = [sum(flag for tier, flag in ((10,1), (20,2), (30,4)) if stars-3 < tier <= stars)
            for stars in scores]
    runs = {}
    for group, stages in [("restart", ["first","midpoint","resume","verify"]),
                          ("continuous", ["continuous","verify"])]:
        latest = max(TESTS.glob("tour_journey-verify-"+group+"_*.log"), key=lambda path:path.stat().st_mtime)
        run = latest.stem.split("-")[-1]
        check(re.fullmatch(group+"_[a-f0-9]{8}",run), "Tour verification id")
        legs = []
        logs = {}
        for stage in stages:
            file = TESTS/f"tour_journey-{stage}-{run}.log"
            text = file.read_text(encoding="utf-8-sig")
            count = len(IDS)//2 if stage in ["first","midpoint"] else len(IDS)
            score = 3*count
            check(not re.search(r"ERROR:|WARNING:|FAILED|Assertion failed",text), file.name)
            check(f"PASS journey {stage} {score} stars using actual controls" in text,file.name+" no score")
            logs[stage] = file.name
            if stage in ["midpoint","verify"]:
                names = re.findall(r"^STATS reloaded (\w+) ",text,re.M)
                check(names==IDS[:count],stage+" restored course order")
            else:
                legs.extend(re.findall(r"^TOUR (\w+) (\S+) ([\d.]+) s, (\d+) gates, (\d+) stars, new gear (\d+)",text,re.M))
        check([r[0] for r in legs]==IDS,"Order of flights")
        check([int(r[4]) for r in legs]==scores,"Star counts")
        check([int(r[5]) for r in legs]==gear,"Equipment thresholds")
        runs[group] = {"logs":logs,"legs":legs}
    check([r[2:] for r in runs["restart"]["legs"]]==[r[2:] for r in runs["continuous"]["legs"]],"Different lap totals")
    return runs

def make_album(data):
    # Inline the small navigation table so the album works under file://
    # with no server, network permission or external player.
    album = (ROOT/"tools/tour_album.html").read_text(encoding="utf-8")
    fields = "key label metres gates one skill target challenge width height frames".split()
    rows = [dict({k:row[k] for k in fields},concept=(OUT/"concepts"/(row["key"]+".png")).is_file()) for row in data]
    check([r["key"] for r in rows]==IDS, "Album order")
    check(all(r["concept"] for r in rows[2:]), "Missing course paintings")
    check(all((MEDIA/(name+".jpg")).stat().st_size>8000 for name in ("cast","wardrobe","maps","atlas")), "Missing boards")
    encoded=json.dumps(rows,ensure_ascii=False).replace("<","\\u003c")
    check(album.count("/*COURSES*/[]")==1,"Album template")
    (OUT/"세계여행.html").write_text(album.replace("/*COURSES*/[]",encoded),encoding="utf-8")


def write_report(data, package, runs):
    worst=min(data,key=lambda i:i["timing"]["fps"])
    best=max(data,key=lambda i:i["timing"]["fps"])
    total=sum(i["metres"] for i in data)
    count = len(data)
    midpoint = count//2
    report=[
        "# 드래곤 레이스 · 월드 투어 검증 기록",
        "",
        "[오프라인 영상 앨범](세계여행.html) · [실행 폴더](Windows/) · [Windows x64 ZIP](DragonRace-WorldTour-Windows-x64.zip) · [한글 설명서](Windows/README-ko.md) · [전체 판정 데이터](tests/course-data.json)",
        "",
        "## 실제 게임 화면",
        "",
        f"[수호수 정면과 비행 후면](media/cast.jpg) · [외형 보상 착용](media/wardrobe.jpg) · [코스 {count}곳 한눈에](media/maps.jpg) · [큰 화면으로 보기](media/atlas.jpg)",
        "",
        f"{count}개 코스의 비행 거리 합계는 {total/1000:.2f}km다. 캐릭터 {len(GUARDIANS)}종에 같은 자동 조향을 적용해 매 물리 스텝 위치와 각 구간 기록을 대조했다. 각 코스의 기본 1랩과 3랩, 간헐적인 키 입력, 투어 도전에서 복귀가 없었다. 정지 상태로 두거나 조작하지 않으면 완주하지 못하는 조건도 확인했다.",
        "",
        "## 주행",
        "",
        "모든 기록은 초 단위다. 기본 1랩과 3랩은 부스트를 쓰지 않았다. 간헐 입력은 무음 헤드리스 프로세스의 Godot 입력 큐에 방향키를 넣고 60Hz 물리 스텝에서 6틱씩 방향을 유지했다. 운영체제의 입력 장치는 조작하지 않았다. 투어는 엔진의 정상 비행 판정을 거쳐 도전 경로와 가속을 함께 사용했다. 목표 시간은 기본 경로와 숙련 주행을 비교해 설정했다.",
        "",
        "| 코스 | 거리 m | 관문 | 1랩 | 3랩 | 간헐 입력 | 투어 | 목표 | 별 | 추가 도전 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for i,r in enumerate(data,1):
        report.append(f'| [{i:02} {r["label"]}](tests/flight-{r["key"]}.json) | {r["metres"]:.1f} | {r["gates"]} | {r["one"]:.2f} | {r["three"]:.2f} | {r["keys"]:.2f} | {r["skill"]:.2f} | {r["target"]:g} | {r["stars"]} | {r["challenge"]} |')
    report += [
        "",
        "세 별은 각각 유효 완주, 추가 도전 성공, 목표 시간 이내 완주로 판정한다. 같은 코스의 별은 여러 시도에 걸쳐 모을 수 있다. 바람 표식 세 개를 이어 통과하면 투어에서만 부스트 게이지가 최대 45%p 보충된다. 표식의 위치·고도·반경과 통과 방향은 판정 데이터에 기록했다.",
        "",
        "## 저장과 이어하기",
        "",
        f'[첫 {midpoint}개 코스](tests/{runs["restart"]["logs"]["first"]})에서 별 {midpoint*3}개를 모은 뒤 [게임을 다시 실행](tests/{runs["restart"]["logs"]["midpoint"]})해 [나머지 {count-midpoint}개 코스](tests/{runs["restart"]["logs"]["resume"]})를 완주했다. [다시 열기](tests/{runs["restart"]["logs"]["verify"]})로 별 {count*3}개와 장식 및 엔딩을 확인했다. [연속 투어](tests/{runs["continuous"]["logs"]["continuous"]})의 주행 시간, 관문 수, 별과 보상 변화가 일치했다.',
        "",
        "저장 시점이 다른 프로필끼리 별을 합치고 헤더나 필드가 손상돼도 다른 지역 진행을 읽는다. 동점 재도전과 별·고스트·기록의 독립적인 파일 오류는 [저장 시험](tests/save_recovery_test.log)에 남겼다. [안내 시험](tests/player_cues_test.log)에서 용암 출구 승인, 안쪽 회랑 유도, 군도 고도, 남은 게이지에 맞춘 보충량도 확인했다.",
        "",
        "## 1920×1080 성능",
        "",
        f'Godot 4.8의 Windows 64비트 실행 파일을 ZIP에서 따로 풀고 {worst["device"]}에서 측정했다. 정해진 코스를 가속 재생하며 렌더 프레임당 60Hz 물리 스텝 세 번을 계산했다. 이때 캡처 및 영상 인코딩은 껐다. 평균은 {worst["timing"]["fps"]:.1f}~{best["timing"]["fps"]:.1f}fps였다.',
        "",
        "p95와 p99는 프레임 시간의 95·99백분위수다. 최저 구간은 평균 프레임 시간이 가장 긴 구간을 뜻한다. 순간 최댓값과 구간 평균은 다를 수 있다. 측정치는 이 PC의 당시 부하를 포함하며 사람의 입력 지연이나 모든 PC의 최솟값을 보장하지 않는다.",
        "",
        "| 코스 | 평균 fps | 평균 ms | p95 ms | p99 ms | 최대 ms | 최저 구간 | 구간 평균 fps | 구간 p95 ms |",
        "|---|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for r in data:
        f=r["timing"]
        sector=r["slowest"]
        report.append(f'| [{r["label"]}](renders/release-{r["key"]}/benchmark.json) | {f["fps"]:.2f} | {f["avg_ms"]:.2f} | {f["p95_ms"]:.2f} | {f["p99_ms"]:.2f} | {f["max_ms"]:.2f} | {sector["name"]} | {sector["fps"]:.2f} | {sector["p95_ms"]:.2f} |')
    report += [
        "",
        "## 영상과 지도",
        "",
        "각 영상은 별도 입력 차단 데스크톱에서 게임의 뷰포트만 저장해 만들었다. 게임 음악과 주행 중 기록한 효과음을 파일에서 합성했다. 재생 환경을 제외한 검사 과정에서는 음성 장치로 소리를 내보내지 않았다. 자동 조향과 별도 디지털 입력 시험 결과이며, 사람의 주관적인 난이도 평가는 포함하지 않는다.",
        "",
        "| 코스 | 영상 | 시간 | 지도와 고도 | 화면 | 검증 | 원화 |",
        "|---|---|---:|---|---|---|---|",
    ]
    for r in data:
        key=r["key"]
        link=f"media/{key}"
        art=f"[원화](concepts/{key}.png)" if (OUT/f"concepts/{key}.png").is_file() else "기존 지역"
        report.append(f'| {r["label"]} | [1랩 영상]({link}/{key}.mp4) | {r["frames"]/30:.1f}초 | [경로]({link}/{key}-route.png) | [플레이]({link}/flight.jpg) | [프레임·오디오]({link}/video-check.json) | {art} |')
    report+=["", "원화는 게임 제작 방향을 정한 이미지다. 비교 화면과 영상은 게임 실행 장면이다.", "",
             "## 배포 확인", "",
             f'ZIP은 {package["directory"]} 폴더에 다시 풀어 배포 폴더와 모든 파일의 해시를 대조했다. 압축을 풀고 실행 파일과 PCK를 같은 폴더에 둔다.',
             "", "배포용 ZIP의 SHA-256", "", "`"+package["sha256"]+"`", ""]
    report += [
        "## 제작·수정 범위",
        "",
        "- [비행](../../../godot/flight.gd), [물리·관문](../../../godot/course.gd), [경로](../../../godot/route.gd), [HUD](../../../godot/hud.gd)에서 같은 [코스 목록](../../../godot/tour/catalog.gd)을 참조한다. ID에 맞는 장면과 음원만 열고 바꿀 때 이전 장면을 해제한다.",
        "- [투어·고스트·수호수·보상](../../../godot/tour/), [지역별 경로·충돌·재질](../../../godot/regions/), [모델·음원](../../../godot/art/), [Blender 제작 코드](../../../tools/blender/), [악보와 합성](../../../tools/tour_score.py) 및 [실행 검사](../../../godot/tests/)를 추가했다.",
        "- [기존 지역 제작 경과](../../../docs/WINDOWS_WORLD_TOUR_PROGRESS.md)와 [산호 용궁·노을 시계도시](../../../docs/WORLD_TOUR_TWELVE.md)에 조형과 비행 시험을 기록했다. 새 두 지역의 음악과 환경음은 OpenAI Sound로 제작하고 게임용으로 편집했다.",
        "- [빌드](../../../tools/world_tour_build.ps1), [격리 촬영](../../../tools/world_tour_render.py), [촬영용 조향](../../../tools/tour_take.gd), [음향과 인코딩](../../../tools/world_tour_video.py), [보고서 생성](../../../tools/world_tour_report.py)은 게임 설치 없이 저장소에서 사용하는 개발 도구다.",
        "",
        "## 단순화와 검증 범위",
        "",
        "- 모든 수호수는 같은 비행 물리와 판정을 사용한다. 옛 엘도라도와 용암 왕국의 기록 키를 읽고 유지한다. [원본 비행 비교](tests/catalog_test.log)와 [지역별 목표 보정](tests/pace_targets.log)에 실제 시험값을 남겼다.",
        "- 큰 구조물은 단순화한 충돌 경계를 사용한다. 식생과 작은 장식을 모두 충돌체로 만들지 않았다. 새 지역의 카메라와 몸체 사이 시야는 실제 모델의 삼각형을 사용한 별도 검사로 확인했다. 이 검사는 두 자동 조향 경로 중심과 좌우를 표본으로 사용하며 모든 자유 비행 위치를 포괄하지 않는다.",
        "- 화면은 Windows의 한국어 글꼴을 쓴다. Windows x64 서명 없는 빌드이고 설치 프로그램이 없다. 60Hz 시뮬레이션의 자동 조향 시험으로 사람의 반응 시간이나 장시간 주행의 난이도까지 측정할 수는 없다.",
        "",
    ]
    (OUT/"검증결과.md").write_text("\n".join(report),encoding="utf-8")


if __name__=="__main__":
    release=verify_package()
    rows=report_rows()
    journeys=verify_journeys()
    make_album(rows)
    write_report(rows, release, journeys)
    (OUT/"measurements.json").write_text(json.dumps({"package":release,"courses":rows,"tour":journeys},ensure_ascii=False,indent=2),encoding="utf-8")
    print("PASS",len(rows),"courses",sum(s["stars"] for s in rows),"stars",release["sha256"])
