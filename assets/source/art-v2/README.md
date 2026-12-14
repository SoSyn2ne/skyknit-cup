# Art V2 source set (`하늘섬 드래곤`)

- `reference/skyknit-rebuild-target.png`: 전체 분위기·색감 목표를 정의하는 무드보드 콘셉트 이미지.
- `reference/dragon-v2-turnaround-sheet.png`: AI 3D 생성기(Tripo / Meshy / Rodin / VARCO) 입력 및 Blender 비례 검사용 **단색 배경·중립 포즈(T-Pose) 드래곤 턴어라운드 레퍼런스 시트**.
- `dragon-v2.blend`는 턴어라운드 시트를 기준으로 프로젝트에서 직접 조형한 주홍 드래곤이다. 2026-12-03 버전 `art-v2.2`는 `tools/blender/build_dragon_art_v2.py`로 재생성한다. 눈꺼풀과 호박색 홍채, 뒤로 휘는 뿔, 가슴 배판, 일곱 갈래 불꽃 꼬리를 포함한다.
- `hub-v2.blend`: `tools/blender/build_hub_art_v2.py`로 생성하는 거점 베이스 지형 및 프롭 조립 원본.

GLB 내보내기, 렌더 이미지, 자동 감사 리포트(`dragon-report.json`, `hub-report.json`)는 `artifacts/art-v2/`에 저장되며, 정식 게임 교체 전까지 프로덕션 번들과 분리된다. 상세 규격과 실행 명령은 `docs/ART_V2_SPEC.md`를 따른다.

## 구름 협곡

`cloud-canyon.blend`의 **Cloud Canyon Flight** 장면은 24fps, 0~240프레임의 비행 시안이다. 석조 아치 맞은편, 풍차 너머로 협곡이 꺾이는 곳에서 넓은 폭포가 구름 속으로 흐른다. 선택된 2번 지형은 `tools/blender/cloud_canyon_valley.py`, 절벽 표면을 따라 흐르는 폭포는 `tools/blender/cloud_canyon_falls.py`에서 생성한다. **Canyon Asset Library** 장면과 Asset Browser에는 절벽 벽면, 부유섬 하부, 무너진 석조 아치가 들어 있다. 세 모듈은 프로젝트 자체 제작물이며, 주홍 드래곤과 풍차는 같은 폴더의 드래곤·거점 원본에서 가져온다.

저장소 루트에서 아래 명령을 실행하면 원본, 지형 모듈 세 개, 우편소와 풍차 마을 GLB(`artifacts/art-v2/canyon-kit/`), 카메라 애니메이션이 포함된 `cloud-canyon.glb`, 대표 프레임 PNG와 `canyon-report.json`이 재생성된다.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b -t 4 --python-exit-code 1 --python tools/blender/build_cloud_canyon.py
npm run dev
```

개발 서버에서 `/canyon-preview.html`을 열면 비행을 재생하거나 슬라이더로 원하는 시점을 볼 수 있다.

`/canyon-preview.html?view=village`는 풍차 마을 전경으로 열린다. 마을 GLB에는 드래곤 우편소, 풍차, 창고와 발송 작업장, 세 종류의 주택 아홉 채, 우물과 도자기 노점, 골목과 언덕 계단, 해당 구역의 지형과 식생이 들어 있다. 최상위 오브젝트 `Eastbank Village`는 마을 중앙의 지면을 원점으로 사용한다. 같은 유형의 집들은 같은 메시를 공유하고 풍차와 바람자루 애니메이션을 포함한다. 모두 프로젝트에서 직접 제작했다. [마을 GLB](../../../artifacts/art-v2/canyon-kit/windmill-village.glb) · [배치와 골목](../../../tools/blender/cloud_canyon_village.py) · [주택 세 종류](../../../tools/blender/cloud_canyon_village_houses.py) · [광장과 노점](../../../tools/blender/cloud_canyon_village_square.py)

풍차 선착장의 창고, 발송 작업장, 하역 장치와 등불은 이 프로젝트에서 만든 모델이다. 목공 세부는 [선착장 목공 모듈](../../../tools/blender/cloud_canyon_carpentry.py), 절벽 위 바람에 휜 나무와 들풀은 [식생 모듈](../../../tools/blender/cloud_canyon_grove.py)에 들어 있다.

풍차 선착장 길 끝의 드래곤 우편소는 프로젝트에서 직접 제작했다. Blender의 Asset Browser에서 `Dragon Airmail Posthouse`를 가져오면 조립된 건물이 배치된다. 본체, 지붕, 차양, 데크는 각각 `Posthouse body`, `roof`, `awning`, `deck` 컬렉션으로도 제공되며 같은 바닥 원점을 쓴다. 단품 GLB에는 데크의 우편물과 움직이는 바람자루가 들어 있다. [조립 원본](../../../tools/blender/cloud_canyon_post_asset.py) · [단품 GLB](../../../artifacts/art-v2/canyon-kit/dragon-airmail-posthouse.glb)

협곡 비행의 날갯짓, 선회, 활공은 [비행 애니메이션](../../../tools/blender/cloud_canyon_flight.py)에서 조정한다. [날개 변형](../../../tools/blender/cloud_canyon_wings.py)은 협곡으로 가져온 드래곤의 손목이 접히는 모양과 날개막이 부푸는 모양을 각각 만든다. 두 움직임은 비행 타임라인에 함께 저장되므로 블렌더와 브라우저에서 같은 시점을 확인할 수 있다.

### 본편 풍차 마을

세 권역의 주택은 풍차 마을의 슬레이트 지붕집, 직조공의 집, 빵집 원형을 공유한다. Blender에서 아래 명령을 실행하면 문턱이 같은 기준면에 놓인 [주택 모델 3종](../../../src/game/world/models/village-homes.glb)이 생성된다. 집들의 위치와 방향은 각 지역에서 정하고 [거리별 주택 배치](../../../src/game/world/villageHomes.ts)에서 같은 모델을 묶어 그린다.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b -t 4 --python-exit-code 1 -P tools/blender/export_village_homes.py
```

물감 장터의 염색장과 천막, 천문 회랑의 관측기와 수원, 잿불 공방의 풀무와 냉각 수조는 프로젝트에서 직접 설계한 Three.js 모델이다. 출발대와 조작 지점은 비행 활동 정의의 월드 좌표를 공유한다. [물감 장터 제작 원본](../../../src/game/world/festivalQuarter.ts) · [천문 회랑 제작 원본](../../../src/game/world/ruinsQuarter.ts) · [잿불 공방 제작 원본](../../../src/game/world/volcanicQuarter.ts) · [세 비행 활동](../../../src/game/world/regionalActivities.ts)

네 권역의 하구, 수로와 산맥, 숲과 경작지는 이 프로젝트에서 만든 비행 지형이다. 수로교의 아치석, 천문대의 황동 고리, 종루와 신호돛대는 각각 월드 좌표에 세운 자체 모델이다. 움직이는 부품과 비행 통과 판정은 동일한 장소 정의를 사용한다. [항로 지형](../../../src/game/world/airwayLandscape.ts) · [시설 제작](../../../src/game/world/airwayLandmarks.ts) · [배치와 상호작용](../../../src/game/world/airwayAtlas.ts)

게임의 풍차 마을은 같은 원본에서 주택 아홉 채, 광장, 풍차, 우편소와 식생을 가져온다. 선착장에서 폭포까지 이어지는 동쪽 강둑은 `Continuous canyon valley`에서 잘라 주변 협곡에 맞췄다. 선착장 남쪽의 비행 데크는 이 버전에서 추가한 프로젝트 자체 모델이다. 캐릭터가 밟는 지면 높이도 같은 강둑에서 추출한다.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b -t 4 --python-exit-code 1 --python tools/blender/export_playable_village.py
```

이 명령은 `public/assets/models/world/windmill-village-{high,low}.glb.gz`와 `src/game/world/windmillVillageGround.json`을 갱신한다. 두 GLB에는 풍차 회전과 바람자루 애니메이션이 들어 있다. 브라우저에서는 협곡에 접근할 때 기기에 맞는 파일을 불러온다. Blender에서 배포본을 검사하려면 gzip 압축을 풀고 glTF 2.0으로 가져온다. 원래 재질과 개별 목공 부품은 `cloud-canyon.blend`에서 편집할 수 있다.
