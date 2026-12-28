# 드래곤 레이스 출시 판단표

2026년 12월 21일 한국 시간 확인. 이 문서는 비용과 준비 순서를 설명하며, 계정 등록이나 심사 완료를 뜻하지 않는다.

## 스팀을 먼저 권하는 이유

시작점이 이미 Godot 4.8로 실행되는 Windows 게임이다. 비행 감각을 바꾸는 문제와 휴대폰 성능·발열을 조절하는 문제를 따로 풀 수 있다. 키보드와 게임패드로 같은 조향, 조건부 부스트와 별 판정, 재도전 및 저장을 검증한 뒤 Android와 iOS에서 같은 코스를 돌며 터치 조작과 성능을 점검한다. 웹판은 독립적으로 보존한다.

[공유된 Threads 글](https://www.threads.com/@tahooki/post/DhEqA0fkR5n)에서 소개한 [독수리 비행 게임의 원작자 설명](https://github.com/nim442/cdmx-eagle)은 하드웨어 가속을 켠 데스크톱 Chrome과 WebGPU를 권장한다. 첫 실행 데이터가 약 305MB이고 이륙·수면 스치기·활공을 구분한다. 이 작품의 물과 날개 표현에서 배울 점은 고도와 속도를 화면으로 느낄 수 있게 만드는 것이다. 원작의 코드나 도시, 독수리, 음원, 이미지를 이 프로젝트로 옮기지 않는다.

| 항목 | PC 먼저 | Android·iOS |
| --- | --- | --- |
| 엔진 | Godot 4.8 Forward+ | 같은 프로젝트의 Mobile 렌더러 |
| 조작 | 키보드와 게임패드 | 가로 터치, 좌우 동시 입력, 노치·화면 안전 여백 |
| 시뮬레이션 | 초당 60회 판정, 순방향 관문과 개인 고스트 | 동일한 판정, 기기 내 기록. 기기 간 동기화는 별도 기능 |
| 모델 | Blender 원본과 GLB, 고유 지형·건물 | 같은 실루엣과 관문 위치를 유지하고 원경 모델, 그림자, 이펙트 예산 조절 |
| 그래픽 | 수면 반사와 그림자, 날개 끝과 깃의 지연, 부스트 잔상 | 반사·그림자 해상도와 렌더 배율을 먼저 조절하고 조작 가독성을 유지 |
| 합격 기준 | 추출한 배포본의 1080p 전체 비행. 평균과 느린 구간을 함께 측정 | 실제 저사양·중급·최신 기기에서 장시간 발열·배터리·저장·백그라운드 복귀·입력 확인 |

[Godot 렌더러 선택](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)과 [엔진 라이선스](https://godotengine.org/license/)를 기준으로 한다. Godot 자체의 상업용 엔진 사용료와 로열티는 없다. 엔진 및 포함 라이브러리의 저작권·라이선스 고지는 배포본에 포함한다.

## Windows 로컬 패키지

- [조작 안내](../godot/README.md)에는 키보드와 패드 위치를 모두 적었다. Godot 표준 버튼과 왼쪽 스틱을 사용한다. Xbox 및 PlayStation 배열의 안내, 패드 연결 해제 시 일시정지, 키보드 전환, 10개 코스의 진행은 엔진에 전달한 가상 입력으로 검사한다. 실물 패드와 Steam Input에서 버튼 이름, 트리거 범위, 컨트롤러 연결과 재접속을 확인하기 전까지 스토어의 전체 컨트롤러 지원 표시는 보류한다.
- [패키지 검사 도구](../tools/steam_preview.py)를 `python -B tools/steam_preview.py`로 실행한다. `artifacts/grand-prix/world-tour/Windows`와 ZIP에서 푼 파일 다섯 개의 크기와 SHA-256을 대조하고 같은 상위 폴더의 `SteamPipe`에 목록과 서식만 생성한다. 실행 파일, 데이터 팩, 설명서와 두 건의 고지만 포함한다. 녹화·로그·세이브는 포함하지 않는다.
- 등록 후 실제로 부여받은 App ID와 Windows Depot ID를 사용한다. [SteamPipe의 로컬 미리보기](https://partner.steamgames.com/doc/sdk/uploading)는 `Preview 1`을 유지한다. 이 저장소는 Steam 계정이나 SDK에 연결하거나 빌드를 전송하지 않는다. 스토어용 출시 검토 전 설치 경로와 `DragonRace.exe`, 오프라인 시작, 전체 화면 및 오버레이, 긴 한글 경로, 업그레이드 후 기존 저장 호환성을 확인한다.

## 첫해 계정·등록비

| 배포처 | 금액 | 적용 시점과 조건 |
| --- | ---: | --- |
| [Steam Direct](https://partner.steamgames.com/steamdirect?l=koreana) | US$100 | 게임마다 한 번 낸다. 그 게임의 조정 총수익이 US$1,000 이상이 되면 정산에 반영된다. |
| [Google Play Console](https://support.google.com/googleplay/android-developer/answer/6112435?hl=ko) | US$25 | 새 개발자 계정의 일회성 등록비다. |
| [Apple Developer Program](https://developer.apple.com/programs/enroll/) | US$99 | 연간 회비이며 현지 가격은 달라질 수 있다. |
| 합계 | **US$224** | 게임 하나를 세 곳에 새로 등록하는 경우. 스팀만 시작하면 US$100이다. |

금액에 세금, 환율·결제 비용, 판매 수수료, 기기·빌드 장비, 등급·인증 관련 비용은 포함하지 않았다. [영국 경쟁심판소 자료 104항](https://www.catribunal.org.uk/sites/cat/files/2025-12/14037721%20Dr.%20Rachael%20Kent%20v%20Apple%20Inc.%20and%20Apple%20Distribution%20International%20Ltd%20-%20%20Judgment%20%5B2025%5D%20CAT%2067%2023%20Oct%202025.pdf#page=49)에 나온 스팀 일반 수수료 30%는 초기 손익 추정용으로만 사용한다. 실제 정산 기준은 계약서에서 확인한다.

## 출시 전 순서

1. Windows 배포본으로 한 코스 무료 체험 분량을 먼저 플레이해 본다. 처음 접한 플레이어가 30초 안에 출발하는지, 첫 완주 후 다시 기록을 줄이려는지 확인한다. 자동 조향으로는 두 질문을 판정할 수 없다.
2. 실제 등록을 진행할 때 소유자가 은행·세금·본인 확인 정보를 제출한다. 등록 서류 확인에 15~30일을 예상한다. [Steam Direct 현재 안내](https://partner.steamgames.com/steamdirect?l=koreana)는 최초 몇 개 제품에 수수료 지급 후 최소 21일의 대기와 출시 예정 페이지 최소 2주 공개를 요구한다. 기간은 겹칠 수 있다. 상점 페이지와 빌드 검토 여유를 별도로 둔다.
3. [Steamworks SDK](https://partner.steamgames.com/doc/sdk?language=english)의 콘텐츠 업로드 도구를 사용한다. API 연동은 선택 사항이다. 오프라인 싱글 플레이부터 내고 [Steam Cloud](https://partner.steamgames.com/doc/features/cloud)나 도전 과제는 편익과 데이터 충돌을 확인한 뒤 추가할 수 있다.
4. 스토어 영상은 실제 비행을 사용한다. [Steam 콘텐츠 설문](https://partner.steamgames.com/doc/gettingstarted/contentsurvey?l=koreana)에서 플레이어에게 제공되는 AI 이용 이미지·모델·음원·문구를 확인한다. 이 프로젝트의 제작용 콘셉트 원화와 실제 배포 에셋을 구분한다. 예를 들어 엘도라도의 하늘 이미지와 생성 지원을 받은 모델·음악 작업 내역은 소유자가 확인할 대상이다. 소유자가 제공한 기존 음악의 상업 배포 권한도 확인한다.
5. [Android 빌드 환경](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html)에서 테스트용 앱을 충분히 검증한 후 소유자의 배포 키로 서명한다. [신규 개인 계정](https://support.google.com/googleplay/android-developer/answer/14151465?hl=ko)은 2023년 11월 13일 이후 생성했다면 12명 이상의 테스터가 14일 연속 참여한 비공개 테스트를 거쳐 프로덕션 액세스를 신청해야 한다.
6. [iOS 빌드](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html)에는 Xcode가 설치된 macOS와 배포 서명이 필요하다. Windows 테스트 결과와 실제 iPhone 검증 결과를 분리한다. 기기별 처리 속도가 부족한 경우에도 비행 판정 간격은 유지한다.
