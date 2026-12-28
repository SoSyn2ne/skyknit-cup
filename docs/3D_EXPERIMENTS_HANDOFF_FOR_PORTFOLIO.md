# 3D 웹 게임 실험 회고 및 `Full-stack-Developer-Portfolio` (Mossbell Farm) 이식 가이드

> 작성일: 2026-11-27  
> 원본 실험 저장소: `dragon-race` (`skyknit-cup` · 하늘섬 드래곤, Vite + Vanilla TypeScript + Three.js WebGL2)  
> 전달 대상 프로젝트: `Full-stack-Developer-Portfolio` (`Mossbell Farm`, Vite + React + TypeScript + Phaser 2D RPG)

---

## 1. 실험 요약 및 솔직한 결론

브라우저 기반 3D 공중 어드벤처·레이스(`하늘섬 드래곤`)와 독립 지형·물리 샌드박스(`/terrain-preview.html`, `?mode=physics`)를 구축하며 **1인 + AI 협업 환경에서 3D 웹 게임의 현실적 한계와 재사용 가능한 엔지니어링 성과**를 검증했습니다.

### 왜 1인/AI 환경에서 풀 3D 게임은 가성비가 떨어지는가 (실측 한계)
1. **3D 아트·지형·충돌의 복합 비용**: 절차 생성 Blender 스크립트나 개별 AI 3D 모델링만으로는 유기적 실루엣·리깅·텍스처 일관성을 맞추는 데 지나치게 많은 반복이 필요합니다.
2. **이종 무료 에셋 혼합 시 톤 붕괴**: Poly Haven 실사 PBR(1K 텍스처 + 스캔 바위)과 Quaternius 로우폴리 에셋을 섞으면 그림체·질감 밀도가 충돌하고 용량·셰이더 비용만 급증합니다.
3. **웹 전송량·모바일 GPU 예산 압박**: GLB 모델 몇 개와 WASM 물리 엔진만 얹어도 초기 번들·전송량이 10 MiB 예산 턱걸이에 도달하며, 소프트웨어 렌더러/모바일에서 그림자·후처리·중복 텍스처 샘플링이 즉시 프레임 드랍으로 이어집니다.

### 그럼에도 확보한 핵심 성과 (2D `Mossbell Farm`에도 바로 쓰이는 자산)
- **초기 JS 번들 87.4% 축소 (gzip 기준)** — 동적 `import()` 분할 패턴 실증
- **저사양 GPU 메모리 지연 할당 + 순수 상태 머신 기반 런타임 자동 화질 하향** 구현 및 단위 테스트 고정
- **단일 스타일 팩 통일 원칙** 실증 — KayKit 단일 팩(공유 팔레트 1장, 1.55 MB) vs 혼합 PBR 실시간 비교
- **GPU Clipmap 1 Draw Call 지형 + GPU 인스턴싱** 아키텍처와 셰이더 1회 조건부 샘플링 최적화
- **순수 로직 분리 + 5뷰포트 실브라우저 WebGL 캔버스 픽셀 검증** QA 체계 (`67개 테스트 파일 · 816개 단위 테스트`, `36개 Playwright E2E 스펙`)

---

## 2. 실험별 구현 내용 및 실측 결과

### 2.1 초기 번들 동적 `import()` 분할 & 저사양 GPU 지연 할당 (`5218b9e`)
- **문제**: `?mode=physics` 숨겨진 물리 놀이터 전용 `PhysicsSession`(`@dimforge/rapier3d-compat` WASM 포함)이 `src/main.ts` 최상단에 정적 import되어, 일반 게임 진입 시에도 5.23 MB 단일 JS 번들을 전부 다운로드함. 또한 모바일 `low` 화질로 시작해도 `EffectComposer`·`UnrealBloomPass`·`ShaderPass` 렌더타겟을 즉시 생성하고 있었음.
- **해결**:
  - `src/main.ts`에서 `PhysicsSession`을 `?mode=physics`/`?mode=bruno` 진입 시 동적 `import()`로 분리 (경쟁 조건 방어용 `physicsLaunchId` 세대 카운터 + 오류 폴백 포함).
  - `src/game/postprocessing/createPostProcessing.ts`에서 `low` 티어 시작 시 `EffectComposer` 할당을 보류하고 `high` 전환 시 최초 1회만 생성하도록 지연 초기화.
- **실측 결과 (`npm run build`)**:

| 항목 | 변경 전 | 변경 후 | 절감 폭 |
| --- | ---: | ---: | ---: |
| 초기 메인 JS (`dist/assets/index-*.js`) | 5,232.18 kB | **888.47 kB** | **-83.0%** |
| 초기 메인 JS (gzip) | 1,913.90 kB | **241.16 kB** | **-87.4%** |
| 분리된 지연 청크 (`PhysicsSession-*.js`) | 메인 포함 | 4,346.82 kB (gzip 1,674.03 kB) | 해당 모드 진입 시에만 로드 |
| 모바일(`low`) 첫 프레임 후처리 렌더타겟 | 즉시 할당 | **0개 (지연 할당)** | 초기 VRAM·셰이더 컴파일 제거 |

### 2.2 런타임 자동 화질 하향 상태 머신 (`src/game/quality/adaptiveQuality.ts`)
- **문제**: 정적 기기 판별(`coarsePointer`, `viewportWidth`, `deviceMemory`, `hardwareConcurrency`)만으로는 실기기 발열·배터리 절전·백그라운드 부하에 따른 프레임 저하에 대응 불가.
- **해결**: 렌더러와 분리된 순수 상태 머신 `stepAdaptiveQuality` + `applyAdaptiveQuality` 도입.
  - **안전장치**: `preference === 'auto'` + 실제 플레이 중일 때만 동작 (수동 `high`/`low` 설정 절대 덮어쓰지 않음, 워밍업 3초 유예, 일시정지·탭 숨김·`> 0.25s` 스파이크 무시, 단계 변경 후 5초 쿨다운).
  - **2단계 방어**:
    1. `high`에서 3초 연속 32fps 미만 → 자동 `low` 전환(그림자·블룸·DOF·구름층·속도선 OFF, DPR ≤ 1.25).
    2. `low`에서도 3초 연속 24fps 미만 → DPR 단계 하향(`0.85 → 0.75` 하한, 기기 기본 DPR보다 업스케일 금지).
- **검증**: 결정적 Vitest 단위 테스트 6종 + 5뷰포트 프로덕션 E2E (`10/10`) + 화질 E2E (`7/7`) 통과.

### 2.3 Terrain3D 알고리즘 WebGL2 이식 (`/terrain-preview.html`)
- **내용**: Godot `TokisanGames/Terrain3D` 핵심 구조를 Three.js(WebGL2/GLSL) 독립 샌드박스로 구현 (`src/terrain3d/`).
  - 5단계 GPU Geomorphing Geometric Clipmap + L-Trim으로 **지형 전체 1 Draw Call (`32,768△`)**.
  - `R32F` Float 하이트맵(4-tap bilinear) + `RGBA8` 비트패킹 컨트롤 맵(재질 슬롯·블렌드·Autoshader 플래그·구멍)으로 실시간 융기/침식/다듬기/평탄/페인트/구멍 편집.
  - 고도·경사·구멍·랜드마크 회피 규칙 기반 GPU `InstancedMesh` 스캐터링 및 지형 편집 시 실시간 재접지.
- **성능 트러블슈팅 성과**: 초기 셰이더에서 5개 슬롯 PBR 텍스처를 중복 샘플링하고 고폴리곤 스캔 암석을 과다 인스턴싱해 소프트웨어 GPU 타임아웃이 발생했으나, **픽셀당 활성 바이옴 조건부 1회 샘플링 + 스캔 암석 제거**로 해결.

### 2.4 CC0 무료 에셋 "단일 스타일 팩 통일" 실증 실험
- **가설**: 여러 무료 사이트에서 에셋을 섞으면 그림체가 싸우므로, **한 작가의 단일 팩 + 공유 팔레트 + 지형 셰이더 톤 통일**이 퀄리티와 용량 모두 유리하다.
- **실험 구성 (`/terrain-preview.html` 실시간 3종 전환)**:
  1. **`혼합(PBR)` (기존)**: Quaternius 로우폴리 + Poly Haven 실사 1K 텍스처 + 스캔 바위(`rock_07`, `moon_rock_01` 2종만으로 ~3.4 MB) → 어두운 실사 바위와 밝은 로우폴리 건물의 질감 괴리 발생.
  2. **`Quaternius 통일`**: 실사 텍스처·스캔 바위 제거, Quaternius 단일 계열 + 스타일라이즈드 지형 → 시각적 잡음 감소.
  3. **`KayKit 통일` (최종 채택)**: **KayKit Medieval Hexagon Pack 1.0 (CC0)** 24종 모델 + **공유 팔레트 텍스처 1장(`hexagons_medieval.png`, 전체 1.55 MB)**만으로 마을(풍차·선술집·시장·집·우물)·성채·감시탑·숲·바위·깃발 구성 + 지형 셰이더(`uStylizedMode`) 색상을 해당 팔레트에 동기화.
- **관찰 결과**: 24종 모델 전체가 기존 스캔 바위 2개 용량의 절반(1.55 MB)에 불과하면서도, 하늘 고원·바람 협곡·화산 칼데라 3개 바이옴 모두 한 게임처럼 일관된 화면을 달성. (5뷰포트 E2E `6/6` 및 비교 스크린샷 육안 검증 완료)

### 2.5 레퍼런스 분석에서 건진 아키텍처 패턴
- **데이터 테이블 기반 구역별 카메라** (메트로배니아 카메라 기획 분석): 구역별 오프셋·이동 영역 제한·해제 트리거를 코드 하드코딩이 아닌 순수 데이터 테이블로 분리하고 0.5초 보간 + 방향 전환 히스테리시스(데드존) + 독립 테스트 씬으로 검증.
- **웹 기반 멀티 플랫폼 배포** (3D 웹 게임 출시 사례 분석): Vite 웹 앱 완성 후 `manifest.webmanifest` 기반 PWA("홈 화면에 추가") → 필요 시 Capacitor 래핑으로 Android 배포.

---

## 3. `Full-stack-Developer-Portfolio` (Mossbell Farm 2D)에 바로 적용할 5가지

`Mossbell Farm`은 이미 `React(규칙·저장) / Phaser(렌더·입력)` 분리가 잘 잡혀 있으므로, 이번 3D 실험에서 검증된 패턴 중 **2D 게임에 즉효가 나는 5가지**만 가져가는 것이 가장 효율적입니다.

1. **초기 번들 점검 및 비초기 모듈 동적 `import()` 분할**
   - `npm run build` 청크 크기를 점검해 첫 화면(`NEW GAME` / `Farm Village`)에 당장 필요 없는 무거운 경로(예: `?village=code` 프로시저럴 프리뷰, 5개 인테리어/항해/광산 씬 데이터, 대형 컷신·도감 패널)를 동적 `import()`로 분리.
   - 주의: 경쟁 조건을 막기 위해 비동기 로드 시 요청 세대 ID(`launchId`)로 취소/전환 가드를 함께 둘 것.
2. **2D 아트 "단일 스타일·팔레트 락" 원칙 고정**
   - 이번 KayKit vs 혼합(PBR) 실험에서 확인했듯, 퀄리티의 핵심은 개별 디테일보다 **화면 내 모든 요소(지형 타일·건물·작물·NPC·UI·파티클)의 팔레트·명도 대비·선 밀도 통일**.
   - 새 계절·지역·프롭 추가 시 이질적 화풍/해상도 에셋을 섞지 말고 기존 `seasons-v1` / `art-remaster-v2` 기준 팔레트와 픽셀 격자(32×32 / 16×16)를 엄격히 유지.
3. **Phaser 2D용 순수 런타임 자동 경량화(`adaptiveQuality`) 이식**
   - `dragon-race`의 `src/game/quality/adaptiveQuality.ts` 순수 상태 머신(워밍업 3초 · 일시정지/탭 전환 제외 · 3초 연속 저프레임 시 단계 하향 · 5초 쿨다운 · 수동 설정 우선)을 그대로 2D로 가져와, 모바일 저프레임 시 **날씨 파티클(비·눈·바람) 밀도 축소 → 밤/조명 오버레이 간소화 → 캔버스 DPR 축소** 순으로 자동 방어.
4. **지역·실내별 데이터 테이블 카메라 프로필 (`cameraController.ts`)**
   - 현재 4개 야외 지역(`Farm Village`, `Whisper Forest`, `River Coast`, `Mine Foothill`) + 5개 건물 내부 + 항해/광산 구역의 카메라 줌·오프셋·경계 클램프·전환 보간 규칙을 순수 데이터 테이블로 일원화하고, 플레이어 방향 전환·회전(`844×390` 가로/세로 전환) 시 급격한 튐을 막는 히스테리시스와 짧은 전환 입력 잠금 적용.
5. **독립 샌드박스 프리뷰 + 캔버스 픽셀 변화/저장 무오염 QA 유지**
   - 새 지역·타일셋·카메라 실험은 본 게임 `localStorage`를 건드리지 않는 격리 프리뷰로 먼저 검증하고, Playwright 검증에 **실제 캔버스 픽셀 명암 분포 + 시간 경과 픽셀 변화 + `44×44` 터치 타겟 + 비겹침 + 콘솔 오류 0** 게이트를 계속 유지.

---

## 4. 이번 3D 실험에서 확인한 Anti-Patterns (반복하지 말 것)

- ❌ **혼합 무료 에셋으로 때우기**: 실사 사진 텍스처 + 로우폴리 모델을 한 장면에 섞으면 퀄리티와 성능 둘 다 손해.
- ❌ **숨겨진 실험 모드의 정적 `import`**: 쓰지 않는 물리/테스트 모듈 하나가 초기 JS 번들을 5~6배 부풀림.
- ❌ **저품질에서도 GPU 자원 선할당**: `enabled = false`만 걸고 렌더타겟·버퍼를 미리 만들면 모바일 초기 메모리와 로딩 시간이 그대로 낭비됨.
- ❌ **세이브·메인 엔트리에 실험 코드 직접 결합**: 독립 HTML 엔트리(`/terrain-preview.html`)와 `.gitignore` 격리(`artifacts/`) 덕분에 본 게임 816개 테스트와 프로덕션 번들을 한 번도 깨지 않고 대담한 실험이 가능했음.

---

## 5. `Full-stack-Developer-Portfolio` 에이전트 전달용 요약 프롬프트

아래 블록을 `Full-stack-Developer-Portfolio` 대화창에 그대로 붙여 넣어 다음 작업 기준으로 활용할 수 있습니다.

```text
3D 실험 프로젝트(dragon-race)에서 검증한 엔지니어링 교훈을 Mossbell Farm(2D Phaser/React)에 적용하려고 해.
참고 문서: c:\ProjectsSY\dragon-race\docs\3D_EXPERIMENTS_HANDOFF_FOR_PORTFOLIO.md

먼저 우리 프로젝트(Mossbell Farm)의 현재 상태를 진단해서 아래 3가지 중 효과가 가장 큰 1개 수직 슬라이스부터 제안해줘:
1. `npm run build` 청크 분석 후 비초기 화면/모드(`?village=code`, 인테리어·항해·대형 패널 등) 동적 `import()` 분할
2. `dragon-race`의 순수 `adaptiveQuality` 상태 머신 패턴을 Phaser 2D(날씨 파티클·조명·DPR 자동 경량화)에 이식
3. 4개 야외 지역 + 5개 인테리어 + 항해/광산용 데이터 테이블 기반 카메라 프로필(`cameraController.ts`) 정리

각 항목별 수정 범위, 예상 효과, 리스크를 짧게 비교한 뒤 진행 여부 물어봐 줘.
```
