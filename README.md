# SKYKNOT CUP · 하늘매듭배

브라우저에서 주홍빛 드래곤을 조종해 세 개의 하늘 군도를 탐험하고, 공중 레이스와 하늘동전 기록 도전에 참여하는 3D 아케이드 비행 게임입니다.

## [월드 투어 바로 플레이](https://sosyn2ne.github.io/skyknit-cup/play/)

설치 없이 Godot 월드 투어를 시작합니다. [용암 왕국](https://sosyn2ne.github.io/skyknit-cup/play/) · [엘도라도](https://sosyn2ne.github.io/skyknit-cup/play/?course=eldorado) · [엘프 숲](https://sosyn2ne.github.io/skyknit-cup/play/?course=forest) · [산호 용궁](https://sosyn2ne.github.io/skyknit-cup/play/?course=coral) · [노을 시계도시](https://sosyn2ne.github.io/skyknit-cup/play/?course=clockwork)

PC에서는 **Enter**로 출발하고 **T**로 월드 투어, **C**로 수호수를 고릅니다. 휴대폰에서는 게임이 자동으로 가로로 열립니다. **출발**을 누르면 바로 비행할 수 있습니다. 왼쪽 아래 **코스 이름**을 누르면 12개 코스 사진이 한 화면에 보입니다. 자유 비행은 순서에 상관없이 1랩 또는 3랩을 고를 수 있습니다. 기록과 고스트는 플레이한 브라우저에 저장됩니다. [웹 실행과 빌드 안내](docs/GODOT_WEB.md)

첫 화면에 **앱 설치**가 보이면 눌러서 브라우저 설치 창을 여세요. 버튼이 없으면 **코스 목록 → 설치 방법**을 확인하세요. iPhone은 Safari의 공유 메뉴에서 **홈 화면에 추가**를 선택하세요. 설치한 앱에서 번호 옆에 **✓** 표시가 있는 코스는 오프라인에서도 플레이할 수 있습니다. [설치와 오프라인 실행](docs/GODOT_WEB.md#앱-설치하기)

## Windows 월드 투어

[Windows x64 최신 ZIP 다운로드](https://github.com/SoSyn2ne/skyknit-cup/releases/latest/download/DragonRace-WorldTour-Windows-x64.zip) · [업데이트와 기록 안내](tools/windows/README-ko.md)

처음 한 번 ZIP을 새 폴더에 모두 풀고 맨 위의 **DragonRace.exe**를 실행하세요. 다음부터는 새 버전이 있으면 **업데이트 후 시작**을 선택할 수 있습니다. 같은 Windows 계정의 기존 기록과 고스트가 유지됩니다. 브라우저 기록은 별도로 저장됩니다.

[Godot 4.8 프로젝트](godot/project.godot)에서 수호수 네 종과 독립 코스 열두 곳, 별 36개, 개인 고스트와 엔딩을 플레이할 수 있습니다. Godot 프로젝트 관리자에서 `godot/project.godot`을 가져온 뒤 첫 리소스 변환이 끝나면 F5로 실행합니다.

직선과 커브에서 좌우로 조향하며 **Shift**(패드 **LT / L2**, 터치 **감속**)를 누르세요. 날개 끝이 하늘색·금색·보라색으로 바뀌며, 감속을 놓으면 충전한 단계만큼 가속합니다. [조작과 설치 안내](godot/README.md) · [12코스 확장 기록](docs/WORLD_TOUR_TWELVE.md) · [기존 Windows 검증 기록](docs/WINDOWS_WORLD_TOUR_PROGRESS.md)

## 기존 브라우저판 콘텐츠

- 10~12개 관문의 싱글 플레이 타임 트라이얼
- 같은 코스를 활용한 로컬 챌린지 미션 6종
- 축제 중심섬, 바람 협곡, 구름 유적지 오픈월드 탐험
- 세 지역 × 10개, 총 30개의 순서형 하늘동전 기록 도전
- 지역별 거리 LOD와 프로젝트 자체 제작 Blender/GLB 구조물
- 키보드와 모바일 터치, 가로·세로 화면 지원
- 레이스·미션·탐험·지역별 동전 최고 기록 로컬 저장

## 기술 구성

- Vite + vanilla TypeScript
- Three.js / WebGL
- Vitest 단위 테스트
- Playwright 5뷰포트 E2E·픽셀·성능·프로덕션 검증
- Blender 4.5 LTS 기반 드래곤·월드 GLB 제작 도구

Unity로 이전하지 않고 Blender에서 제작한 GLB를 Three.js 런타임에 직접 로드합니다.

## 실행

```bash
npm install
npm run dev
```

프로덕션 빌드와 주요 검증:

```bash
npm test
npm run typecheck
npm run lint
npm run build
npm run test:e2e
npm run test:performance
npm run test:production
```

## 조작

| 동작 | 키보드 | 터치 |
| --- | --- | --- |
| 선회·상승/하강 | 방향키 또는 WASD | 왼쪽 조이스틱 |
| 돌풍 부스트 | Space | 돌풍 버튼 |
| 탐험 감속/호버 | C 또는 Ctrl | 감속 버튼 |
| 착륙·재이륙 | E | 상황 동작 버튼 |
| 지도 | M | 지도 버튼 |
| 일시정지 | Esc | 일시정지 버튼 |

## 현재 상태

**RC6 / 하늘동전 기록 도전 자동 검증 완료 / 실기기·사람 플레이테스트 대기**

- 단위 테스트 298개 통과
- 필수 뷰포트: `1440x900`, `1280x720`, `844x390`, `390x844`, `320x568`
- 레이스·탐험 데스크톱/모바일 30초 측정 중앙값 60fps
- 프로덕션 gzip 약 1.86MiB

상세 결과는 [RC6 자동 QA 보고서](docs/MILESTONE_25_RC6_AUTOMATED_QA_REPORT.md), 사람 검증 항목은 [RC6 플레이테스트 인계](docs/RC6_COIN_RUN_PLAYTEST_HANDOFF.md)를 참고하세요.
