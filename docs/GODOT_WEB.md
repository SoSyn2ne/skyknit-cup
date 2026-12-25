# 드래곤 레이스 월드 투어 웹판

[월드 투어 플레이](https://sosyn2ne.github.io/skyknit-cup/play/) · [엘도라도에서 시작](https://sosyn2ne.github.io/skyknit-cup/play/?course=eldorado) · [엘프 숲에서 시작](https://sosyn2ne.github.io/skyknit-cup/play/?course=forest)

처음에는 용암 왕국을 엽니다. **코스 목록**에서 사진을 누르면 그 코스만 추가로 받습니다. 자유 비행에서는 첫 코스부터 마지막 코스까지 순서에 상관없이 고를 수 있습니다. 주소를 복사해 현재 코스의 시작 화면을 공유할 수 있습니다. 월드 투어는 엘도라도에서 시작하며 별과 진행도는 각자의 브라우저에 남습니다. 비공개 탐색, 사이트 데이터 삭제, 저장소 차단 시 기록이 사라질 수 있습니다. Windows 저장 파일과 자동으로 동기화되지 않습니다.

| 동작 | 키보드 |
| --- | --- |
| 출발·다음 지역 | Enter |
| 월드 투어와 자유 비행 전환 | T |
| 수호수 선택 | C, 좌우 방향키, Enter |
| 코스 선택·랩 수 변경 | 좌우 방향키·Tab |
| 조종·부스트 | WASD 또는 방향키·Space |
| 공중 드리프트 | 커브 방향으로 돌며 Shift를 누르고, 금색 구간에서 놓기 |
| 고스트·소리·속도 효과 | G·M·V |
| 일시정지·재시작·일시정지 중 코스 복귀 | Esc·R·Backspace |

터치 기기에서는 가로 화면의 스틱과 버튼을 사용합니다. 비행 도중 세로로 바꾸면 멈춥니다. 가로로 되돌리고 **계속**을 누르세요. 브라우저에 따라 첫 키 입력이나 터치 후 소리가 시작됩니다.

## 실행 조건

[Godot의 웹 내보내기](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)에 맞춰 WebGL 2와 WebAssembly를 사용합니다. 브라우저의 하드웨어 가속을 켜고 gzip 스트림 해제를 지원하는 최신 브라우저로 여세요. 첫 방문에는 다운로드가 끝나도 GPU가 셰이더를 준비하는 동안 잠시 기다릴 수 있습니다.

Windows와 같은 3D 모델, 지형, 비행 물리, 사운드와 투어 규칙을 사용합니다. 웹은 Compatibility 렌더러로 그리므로 화면 공간 음영, 반사, 발광과 그림자 경계에 차이가 있습니다. 웹 빌드에서만 셰이더 출력과 정점 색 변환을 적용합니다. PC 원본 모델과 재질 파일은 그대로 유지합니다.

## 재현

Godot 4.8 안정판과 해당 버전의 내보내기 템플릿에서 꺼낸 `templates/web_nothreads_release.zip`, Python 3.11 이상을 사용합니다. [Pages 배포 설정](../.github/workflows/deploy.yml)에 리눅스 에디터와 템플릿의 SHA-512가 고정되어 있습니다. 기존 웹판을 먼저 빌드한 후 저장소 루트에서 다음 명령으로 월드 투어 파일을 추가합니다.

```sh
npm run build -- --base=/skyknit-cup/
python -B -m unittest tools.tests.test_world_tour_web
python -B tools/world_tour_web.py --godot /path/to/godot --template /path/to/web_nothreads_release.zip
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

로컬 주소는 `http://127.0.0.1:8080/play/`입니다. `dist/play/index.html`을 파일로 직접 열면 브라우저가 리소스 로드를 차단할 수 있습니다. 호스팅 시에는 `dist/play/` 전체를 함께 올립니다. 모든 파일 경로는 해당 디렉터리를 기준으로 합니다.

이미 설치된 Playwright Chromium으로 별도 프로필에서 화면을 띄우지 않고 무음으로 검증합니다. 두 번째 명령은 실제 시간으로 엘도라도 1랩을 주행한 다음 다시 열어 투어 진행 상태를 검사합니다. 플레이 입력은 해당 브라우저에만 전달됩니다.

```sh
node tools/world_tour_web_test.mjs http://127.0.0.1:8080/play/
node tools/world_tour_web_test.mjs http://127.0.0.1:8080/play/ --lap
```

## 배포 구조와 출처

- [빌드 도구](../tools/world_tour_web.py)는 Web 프리셋으로 내보낸 각 파일의 전체 경로와 `.import` 리매핑을 확인합니다. Godot의 PCKPacker로 공통 파일과 열 지역을 분리합니다. 첫 실행에는 공통 파일과 선택한 지역만 로드하고, 이후 성공적으로 받은 지역은 탭을 닫을 때까지 다시 사용합니다.
- 단일 스레드 템플릿을 사용합니다. 정적 호스팅에서도 전송량을 줄이기 위해 WebAssembly와 각 PCK를 gzip으로 압축하고, 생성되는 엔진 로더에서 Wasm 응답을 스트림으로 해제합니다. 템플릿 로더 형식이 바뀌면 빌드가 중단되므로 엔진 버전을 올릴 때 함께 확인합니다.
- [Godot 4.8](https://godotengine.org/download/archive/4.8-stable/)의 [MIT 라이선스](../tools/tour_web/GODOT-LICENSE.txt)와 [제삼자 고지](../tools/tour_web/GODOT-COPYRIGHT.txt)를 함께 배포합니다. 게임 안에서 브라우저의 설치 글꼴을 읽을 수 없어 [나눔고딕 Bold](https://github.com/google/fonts/tree/main/ofl/nanumgothic)를 웹 공통 팩에 포함합니다. 글꼴 저작권은 NHN Corporation에 있으며 [SIL Open Font License 1.1](../tools/tour_web/OFL.txt)을 따릅니다.
- 로딩과 코스 목록의 이미지는 게임 엔딩에서도 쓰는 [지역 사진](../godot/art/journey)입니다. 빌드 결과, 테스트 캡처와 로그는 저장소에 넣지 않습니다.
