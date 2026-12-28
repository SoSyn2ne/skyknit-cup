# 브루노 시몽의 섬에서 할 수 있는 일

공식 저장소의 커밋 `70764a9`을 기준으로 지역 클래스, 배치 모델, 입력 처리와 업적 등록을 대조했다. 좌표는 수평축 `(X, Z)`이며, 표의 세 번째 수는 방문을 기록하는 원의 반경이다. 배치 모델의 `refZoneBounding` 값을 소수 한 자리로 반올림했다. 이 원에 들어가면 방문이 기록된다. 사물 조작은 별도로 수평 거리 2.5 미만에서 활성화된다. 이 커밋에서는 후보 순회 중 최단 거리를 갱신하지 않아서, 범위가 겹치면 마지막으로 검사한 유효 후보가 선택된다. [13개 지역 등록][registry] · [실제 GLB 배치][glb] · [지역 판정][bounding] · [사물 접근 판정][points]

## 섬의 13개 지역

| 지역 | 방문 중심 X, Z · 반경 | 어디서 무엇을 하면 무엇이 달라지는가 |
|---|---|---|
| 출발지 Landing | 45.6, 36.4 · 17.2 | 키오스크에서 지도를 펴고 별도 표지에서 조작법을 연다. 글자를 차로 치면 충돌음이 난다. 모닥불의 `Res(e)t`는 월드 오브젝트를 초기화하고 불과 소리를 켠다. 출발지 원을 처음 벗어나는 것도 업적이다. [키오스크·글자][landing] · [모닥불·출발][bonfire] |
| 경력 Career | 25.8, −0.9 · 10.9 | 차로 연표를 따라 움직이면 해당 구간의 돌이 올라오고 경력 문구가 드러난다. 연도 숫자는 차의 Z 위치에 맞춰 2008년부터 2025년까지 바뀐다. [연도 범위][years] · [위치별 반응][career] |
| 프로젝트 Projects | 35.8, 13.4 · 7.2 | 전시대 앞에서 조사하면 카메라가 작품으로 이동하고 주행이 잠시 멈춘다. 작품과 그 안의 이미지를 각각 넘기며 외부 사이트를 열 수 있다. 서로 다른 작품 8개를 열람하면 업적이다. 풀무·연마기·모루의 망치는 자동으로 움직인다. [전시 진입][portfolio] · [탐색][projectnavigation] · [8개 작품][projects] · [대장간 연출][forge] |
| 실험실 Lab | 13.1, 17.7 · 7.2 | 실험대 앞에서 고정된 관람 시점으로 전환한다. 미리보기와 제목을 넘기고 선택한 실험의 외부 URL을 연다. 가마솥과 기어가 놓인 공간에서 실험 13개를 발견한다. 프로젝트 전시장과 별도 업적으로 센다. [관람 모드][lab] · [외부 링크][laburl] · [13개 실험][labdata] |
| 쿠키 오븐 Cookie | 11.4, 34.2 · 7.3 | 오븐 앞에서 쿠키를 수락할 때마다 쿠키 한 개가 튀어나오고 열기와 종소리가 반응한다. 브라우저 쿠키와 로컬 업적 횟수가 늘고, 공유 계수에는 증가분을 묶어서 보낸다. [쿠키 생성·저장][cookie] · [공유 집계][cookieconnect] |
| 소셜 광장 Social | 30.3, −25.8 · 15.8 | 반원형 표지에서 X·Bluesky·YouTube·메일·Twitch·GitHub·LinkedIn을 열고, Discord는 게임 안의 선택창을 연다. 별도 `OnlyFans` 지점은 물리 오브젝트인 선풍기를 배출한다. 동상을 충분히 기울이면 또 다른 업적이다. [표지 배치][social] · [목적지][links] · [선풍기][fan] · [동상][statue] |
| 제단 Altar | 76.1, −24.8 · 12.4 | 제단 중심 아래 1.25에 놓인 반경 2.5 구에 차량이 들어가면 광선·입자·종소리가 나오고 차가 사망 처리된다. 희생 업적이 기록되고 공유 카운터에 기여를 전송한다. 토네이도는 서버의 재앙 시작 상태를 받아 별도로 작동한다. [희생 구역][altar] · [재앙 시작][tornserver] |
| 화장실 Toilet | 66.9, 66.7 · 6.1 | 작은 변소를 들이받아 기울이면 업적이 기록된다. 월드 위쪽과 객실 위쪽의 내적이 0.4 미만일 때 판정한다. 밤에는 `moon` 메시가 보인다. [객실의 기울기와 밤 표시][toilet] |
| 볼링장 Bowling | 2.3, 68.9 · 17.3 | 공과 핀 10개가 물리적으로 움직인다. 재배치 전까지 모든 핀이 한 번씩 기준 이상 기울면 전광판에 스트라이크가 뜨고 색종이·효과음·업적이 따라온다. 투구 횟수 제한은 이 판정에 없다. 레인 가드를 올리거나 내리고, 공·핀을 재배치하고, 주크박스에서 다음 곡을 재생할 수 있다. [핀 배치][glb] · [스트라이크 판정][bowl] · [가드][bump] · [주크박스][jukebox] |
| 서킷 Circuit | −17.7, 7.1 · 19.5 | 출발 표지를 작동하면 카운트다운과 신호등이 켜진다. 목표 관문을 순서대로 통과해 출발선을 다시 넘으면 완주한다. 이동 장애물, 코스 이탈 복귀, 기록 경쟁이 이어진다. [출발][circuitstart] · [관문 전환][circuit] · [장애물·이탈][circuitupdate] |
| 제작 비화 Behind the Scene | 52.5, −12.0 · 8.2 | 차량이 접근하면 포털 바닥의 석판 높이가 달라진다. 포털의 상호작용 지점을 누르면 사용 기술, 제작기와 소스 링크를 모은 메뉴가 열린다. [석판 거리 계산][behind] · [메뉴 열기][behindopen] |
| 업적 기둥 Achievements | 70.8, 9.6 · 10.1 | 기둥 문양이 전체 업적 달성률에 따라 빛난다. 기둥 앞에서 목록과 보상을 연다. 근처 폭포 뒤 원통에 들어가면 숨은 업적이 열린다. [문양·목록][acharea] · [폭포 뒤 판정][waterfall] |
| 타임머신 Time Machine | −55.2, −67.6 · 7.3 | TV 앞 표지로 2019년판 포트폴리오를 연다. TV 자체를 치면 두 화면이 번갈아 바뀌고 첫 충돌에서는 경보음이 난다. 1초간 연속 충돌 입력을 막는다. [링크와 TV][timemachine] |

## 경기와 소셜의 상세 규칙

- **서킷**에는 출발선을 포함해 이름순으로 정렬되는 관문 기준점 8개가 있다. 출발선 → 중간 7개 → 출발선 순으로 총 9회 판정한다. 매 통과에서 목표가 바뀌고 소리·문·구간 기록이 갱신된다. 낙하하면 마지막 관문, 아직 통과 전이면 출발 위치에서 복귀한다. [원본 관문 배치][glb] · [순서와 기록][circuit] · [복귀 위치][circuitlast]
- **경기 결과**는 정상 완주와 30초 미만 완주를 따로 기록한다. 서버 연결 중에는 상위 10위 진입 여부를 계산해 결과창을 구성한다. 3글자 태그, 선택한 국가, 총 밀리초, 관문별 시간을 전송한다. 순위표 업적은 클라이언트가 제출할 때 기록한다. 공개 코드로 서버의 최종 저장·검증까지 판정할 수 없다. [완주와 상위 10위][circuitend] · [제출 데이터][circuitpost] · [서버 연결·해제][circuitreset]
- **방명록 Whispers**는 지도 전체에서 이용한다. 자유 주행 중 T로 열어 현재 차량 위치, 선택한 국기, 짧은 글을 보낸다. 다른 차가 그 위치에 접근하면 가까운 메시지가 말풍선으로 나타난다. 화면 안내는 1인당 한 건, 최근 30건, 글 30자이며, 연결이 끊기면 제출과 기록 저장을 사용할 수 없다. 실제 타인에게 전송하거나 순위표에 등록하는 행위는 이번 조사에 포함하지 않았다. [이용 안내][whisperUI] · [전송 조건][whisper] · [근접 말풍선][bubble]

## 캐릭터와 사물 발견

- **모델로 확인한 인물형 사물.** 소셜 광장에는 `boyPhysicalDynamic`, `baguiraPhysicalDynamic`, `sudoPhysicalDynamic`, `refStatuePhysicalDynamic`이 있다. 게임은 이름의 `PhysicalDynamic`을 읽어 동적 물체로 생성한다. 동상에는 전용 업적 판정이 있다. 나머지 셋에 대화·의뢰·추종 AI를 연결하는 코드는 이 지역에서 확인되지 않았다. 모델 이름으로 인물의 실명이나 동물 종을 추정하지 않았다. [소셜 모델][glb] · [물리 오브젝트 해석][prop] · [지역 등록 동작][fwa] · [동상 판정][statue]
- **손대면 움직이는 소품.** 출발지에는 게임패드·전화기·글자, 볼링장에는 의자·테이블·케첩과 머스터드, 화장실에는 휴지·발판, 타임머신에는 컵·의자가 각각 동적 물체로 배치됐다. 출발지의 검, 볼링장 간판 등은 모델에서 확인되지만 별도 보상은 찾지 못했다. 일반 풍경 모델은 다리·현무암·도로 같은 요소를 배치한다. [지역 모델][glb] · [일반 풍경 등록][scenery] · [글자 충돌음][landing]
- **폭발 상자.** 섬에 배치된 상자는 충돌 후 딸깍 소리를 내고 0.4초 뒤 불덩이와 폭발음을 내며 사라진다. 같은 상자를 여러 번 터뜨려도 고유 ID 하나로 센다. 목표는 서로 다른 20개다. [충돌][hit] · [폭발과 ID][crates] · [업적 조건][data]
- **숨은 차량 외형.** 키보드에서 ↑↑↓↓←→←→, B, A 순으로 입력하면 옛 차량과 기본 차량 모델을 번갈아 적용한다. 성공 시 색종이가 나오고 업적을 얻는다. 방향키의 WASD 대체와 마지막 A의 Q 대체도 구현돼 있다. [코나미 입력·차량 교체][konami]
- **활성 경로와 별도인 파일.** `EasterArea`는 메뉴를 여는 코드가 있지만 13개 지역 등록 목록에 없다. Black Friday에는 조각을 모으는 구현이 남아 있으며, 이 커밋의 기본 게임·월드 생성 경로에서 실행되지 않는다. 소셜 광장의 FWA 이벤트도 초기화 호출이 주석 처리돼 있다. [지역 등록][registry] · [EasterArea][easter] · [조각 수집 코드][bf] · [게임 생성][game] · [월드 생성][world] · [FWA 호출부][fwa]

## 등록된 업적 38개

| 분류 | 클라이언트 데이터의 모든 목표 |
|---|---|
| 장소와 작품 · 6개 | 출발지 떠나기, 13개 지역 방문, 프로젝트 8개 열람, 실험 13개 열람, 폭포 뒤 진입, 선풍기 생성. |
| 쿠키와 소통 · 5개 | 쿠키 1·10·100·1,000개로 각각 1개, Whisper 전송. |
| 주행 · 10개 | 바다로 나가기, 차량 뒤집히기, 앞·뒤 공중제비 각각 성공, 서스펜션 작동 누적 4회, 경적 10회, 고도 15 도달, 누적 거리 1·10·100km. 바다 업적은 월드 중심에서 수평 거리 120 초과로 판정한다. [거리·높이][driver] · [공중제비][flip] |
| 충돌과 경기 · 7개 | 서로 다른 폭발 상자 20개, 볼링 스트라이크, 변소 쓰러뜨리기, 동상 쓰러뜨리기, 서킷 완주, 30초 미만 완주, 순위표 기록 제출. |
| 시간과 날씨 · 6개 | 한 세션에서 하루 주기 경과, 제단에 희생, 재앙의 토네이도에 가까이 가기, 눈 목격, 비 목격, 차가 번개에 맞기. [시간][driver] · [토네이도 거리][tornado] · [눈][snow] · [비][rain] · [낙뢰][lightning] |
| 시스템과 비밀 · 4개 | 월드 사물 리셋, 코나미 코드, 디버그 UI 활성화, Hacker. Hacker는 정의돼 있지만 공개 클라이언트 전체에서 이 이름으로 진행도를 올리는 호출은 찾지 못했다. [디버그 판정][debug] · [전체 업적 정의][data] |

게임은 얻은 업적과 고유 방문 집합을 로컬 저장소에 보관한다. 일부 업적은 같은 행동의 다른 임곗값이다. 총 38개와 보상 6개에 적용되는 코드 식으로 계산하면 차량 도색 해금은 **0·8·15·23·30·38개**다. 순서는 빨강, 주황, 흰색, 검정, 불꽃, Abyssal이다. 따라서 마지막 외형의 조건과 일반 플레이에서 전 업적을 얻을 수 있는지는 별도로 보아야 한다. [업적 원본][data] · [저장][progress] · [해금 계산][reward] · [도색 목록][skin]

[registry]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/Areas.js#L23-L46
[glb]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/static/areas/areas-compressed.glb
[bounding]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/Area.js#L72-L101
[points]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/InteractivePoints.js#L579-L630
[landing]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/LandingArea.js#L24-L110
[bonfire]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/LandingArea.js#L217-L265
[career]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CareerArea.js#L268-L374
[years]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CareerArea.js#L151-L159
[portfolio]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/ProjectsArea.js#L1296-L1357
[projects]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/data/projects.js#L1
[projectnavigation]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/ProjectsArea.js#L1416-L1513
[forge]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/ProjectsArea.js#L1535-L1555
[lab]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/LabArea.js#L1276-L1333
[laburl]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/LabArea.js#L732-L739
[labdata]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/data/lab.js#L1
[cookie]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CookieArea.js#L462-L501
[cookieconnect]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CookieArea.js#L405-L450
[social]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/SocialArea.js#L34-L65
[fan]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/SocialArea.js#L145-L196
[statue]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/SocialArea.js#L289-L309
[links]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/data/social.js#L1-L10
[altar]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/AltarArea.js#L392-L444
[bowl]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/BowlingArea.js#L548-L605
[bump]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/BowlingArea.js#L344-L406
[jukebox]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/BowlingArea.js#L479-L498
[circuit]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L384-L427
[circuitstart]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L581-L644
[circuitlast]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L669-L704
[circuitend]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L1587-L1617
[circuitpost]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L1283-L1304
[circuitupdate]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L1630-L1672
[circuitreset]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/CircuitArea.js#L1466-L1498
[acharea]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/AchievementsArea.js#L260-L302
[waterfall]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/AchievementsArea.js#L323-L343
[behind]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/BehindTheSceneArea.js#L57-L81
[behindopen]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/BehindTheSceneArea.js#L117-L148
[toilet]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/ToiletArea.js#L16-L54
[timemachine]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/TimeMachineArea.js#L18-L79
[prop]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Objects.js#L116-L163
[scenery]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Scenery.js#L13-L37
[crates]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/ExplosiveCrates.js#L121-L147
[hit]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/ExplosiveCrates.js#L28-L59
[konami]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/KonamiCode.js#L12-L76
[data]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/data/achievements.js#L5-L237
[progress]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Achievements.js#L42-L73
[reward]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Achievements.js#L167-L199
[skin]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/index.html#L521-L561
[notify]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Achievements.js#L447-L496
[driver]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Player.js#L631-L674
[flip]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Physics/PhysicsVehicle.js#L344-L395
[rain]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/RainLines.js#L233-L247
[snow]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L427-L439
[lightning]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Lightnings.js#L433-L447
[tornado]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tornado.js#L233-L244
[tornserver]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tornado.js#L121-L140
[debug]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Game.js#L210-L216
[whisper]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Whispers.js#L287-L326
[bubble]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Whispers.js#L473-L510
[whisperUI]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/index.html#L626-L646
[easter]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/EasterArea.js#L13-L26
[bf]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/BlackFriday/BlackFriday.js#L161-L238
[fwa]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Areas/SocialArea.js#L24-L31
[world]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/World.js#L1
[game]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Game.js#L72-L215
[server]: https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/readme.md#L1-L20

