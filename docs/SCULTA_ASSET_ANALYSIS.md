# Sculta를 드래곤 레이싱 에셋에 써 본 결과

우편소의 편지 투입구, 경첩, 도르래처럼 치수를 정하고 반복해서 쓰는 부품은 Sculta로 제작할 수 있다. 완성된 건물의 조립 구조와 드래곤의 날갯짓은 Blender 원본에서 관리하는 편이 좋다. 같은 도구로 새 부품을 만들고 기존 우편소도 불러와 두 작업의 결과를 확인했다.

## 어디서 어떤 기능을 처리하나

| 구성 | 확인한 역할 |
| --- | --- |
| Sculta-Pipe | 에이전트나 사람이 치수와 연산 순서를 작성한다. 예를 들어 판의 모서리를 둥글게 깎고, 편지 구멍과 나사 구멍 두 개를 빼고, 황동 재질을 지정한다. |
| Rust 모델링 엔진 | 다면체의 합집합과 차집합, 모서리 가공 등을 계산하고 결과 메시를 검사한다. npm판에서는 같은 계열의 엔진을 WebAssembly로 호출한다. |
| MCP 서버 | `eval`로 모델을 만들거나 수정하고, `inspect`로 치수·부피·열린 모서리를 검사한다. `tx`는 체크포인트와 실행 취소, `export`는 모델 또는 이미지 출력을 담당한다. |
| Blender 연결 | `.blend` 출력을 요청하면 설치된 Blender가 임시 GLB를 새 장면으로 읽어 저장한다. 기존 Blender 장면을 열고 그 안의 리그를 편집하는 경로는 이 변환기에 없다. |

[프로젝트 설명](https://github.com/wrong-nebula/sculta) · [MCP 명령 구현](https://github.com/wrong-nebula/sculta/blob/c2d1aa94b5be42c4445678d0114efd30eaaed51a/bin/sculta-mcp.mjs) · [WebAssembly 연결](https://github.com/wrong-nebula/sculta/blob/c2d1aa94b5be42c4445678d0114efd30eaaed51a/lib/edge.mjs) · [Blender 변환기](https://github.com/wrong-nebula/sculta/blob/c2d1aa94b5be42c4445678d0114efd30eaaed51a/bin/blend-bridge.mjs)

## 황동 편지 투입구 제작

78 × 20 × 3 mm의 판에 50 × 9 mm 투입구와 지름 3.6 mm 나사 구멍 두 개를 냈다. Sculta의 검사에서 닫힌 입체 한 개, 열린 모서리 0개, 삼각형 332개가 나왔다. GLB를 Blender 4.5.10에서 다시 열어 외곽 치수와 삼각형 수가 일치하는 것을 확인했다. 금속성과 거칠기도 GLB에 기록됐다. 이 부품은 별도로 만든 제작 샘플이다. [제작 명령](../artifacts/art-v2/sculta-audit/check/letter-slot.sculta) · [렌더 이미지](../artifacts/art-v2/sculta-audit/check/letter-slot.png) · [GLB](../artifacts/art-v2/sculta-audit/check/letter-slot.glb) · [측정값](../artifacts/art-v2/sculta-audit/check/check.json)

## 완성 우편소를 불러와 다시 내보낸 결과

같은 배포판에 협곡 우편소 GLB의 사본을 넣었다. 엄격 검사에서는 열린 모서리 577개 때문에 가져오기가 취소됐다. 바람자루처럼 두께가 없는 면도 포함된 게임 모델을 하나의 닫힌 입체로 검사한 결과다. 엄격 검사를 꺼도 유효한 입체로 판정되지는 않았지만, 메모리에 남은 메시를 GLB로 내보내 어떤 정보가 살아남는지 측정할 수 있었다. [원본과 출력 측정값](../artifacts/art-v2/sculta-audit/posthouse-roundtrip.json)

| 항목 | Blender 원본 GLB | Sculta 0.4.6 출력 |
| --- | ---: | ---: |
| 삼각형 | 7,877 | 7,877 |
| 장면 노드 / 메시 | 14 / 9 | 1 / 1 |
| 정점색이 있는 프리미티브 | 9 | 0 |
| 형태가 변하는 메시 / 애니메이션 클립 | 1 / 1 | 0 / 0 |

이 결과는 npm 배포판 `sculta-3d@0.4.6`에 해당한다. 조사 시점의 GitHub `main`에는 정점색 왕복 테스트가 추가돼 있다. 해당 커밋으로 우편소를 다시 빌드해 측정하지는 않았다. [개발판 정점색 테스트](https://github.com/wrong-nebula/sculta/blob/739a894047181249f900253cc953dec98a517fd4/crates/sculta-core/tests/vertex_colors.rs#L59-L81)

## 분석 범위

npm 배포본의 SHA-512를 확인한 뒤 REA로 JavaScript 진입부 8개를 분석했다. 파싱 실패는 0개였다. Rust 내부 계산은 공개 소스와 배포된 WASM의 실제 입출력을 대조했다. Windows에서는 REA의 프로세스 녹화가 지원되지 않아 실행 검증은 Node 22.20과 Blender에서 진행했다. 게임 프로젝트에 새 의존성을 설치하지 않았다. [REA 분석 기록](../artifacts/art-v2/sculta-audit/rea-summary.json) · [배포판 소스](https://github.com/wrong-nebula/sculta/tree/c2d1aa94b5be42c4445678d0114efd30eaaed51a)
