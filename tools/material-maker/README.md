# 엘도라도 호수의 바람결

`wind.ptex`는 이 프로젝트에서 만든 Material Maker 그래프다. 넓은 바람 영역과 가로로 긴 두 겹의 노이즈를 결합한다. 저주파 영역이 잔물결의 세기와 위치를 바꾼다. 셰이더에서는 선형 데이터로 읽고 R 채널을 사용한다. 가로축은 월드 X, 세로축은 월드 Z에 대응한다.

## 다시 만들기

[Material Maker 1.8 소스](https://github.com/RodZill4/material-maker/tree/1.8)를 `artifacts/golden-hour/material-maker/material-maker-1.8`에 풀고 저장소 루트에서 실행한다. Godot 4.8 Windows 콘솔 실행 파일의 경로는 `-Engine`, 작업용 Material Maker 소스 경로는 `-Source`로 지정할 수 있다.

```powershell
.\tools\material-maker\render-wind.ps1
```

[공식 내보내기 방법](https://rodzill4.github.io/material-maker/doc/command_line.html)의 Blender 프로필로 1024×1024 회색조 이미지를 출력한다. `artifacts/golden-hour/material-maker/wind.png`에서 결과를 확인한 뒤 원하는 게임 리소스 위치에 복사한다. 게임 실행 시 별도 도구가 필요하지 않다.

검증 환경에서 Windows 배포본 1.8의 CLI가 중단되어 같은 버전의 공식 소스를 Godot 4.8에서 실행했다. 스크립트는 내보내는 동안 작업용 소스의 Steam 초기화만 생략하고 원본을 복구한다. GPU가 필요한 내보내기는 일반 렌더러로 진행한다. 종료 시 도구 자체의 스레드 경고가 남을 수 있다.

RTX 5060에서 반복 생성한 PNG의 SHA-256은 `ebea5008f4ce86d2ea98f812a47bae1be37fe845e305481ec3891b2ec2217b09`였다. 평균 밝기 0.461, 표준편차 0.214였다. 이웃 픽셀의 평균 절대 차이는 8비트 기준 X축 2.00, Y축 14.47이었다. 반복 경계는 각각 1.52와 14.88이었다.
