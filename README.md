**한국어** · [English](README.en.md)　·　[원본 커밋과 라이선스](SOURCES.md) · [자동 검증](.github/workflows/offline.yml)

# F2 · 드릴 나사 삽입 경로 설계

## 언제 사용하나요?

같은 나사에 드릴을 여러 방향에서 접근시킬 때 사용합니다. 접근 경로만 바꾸고 실제로 나사를 누르는 구간은 고정해, 경로에 따른 차이를 비교할 수 있습니다.

> **예시** · 직선 1개와 곡선 변형 10개를 비교합니다. 11개 경로 모두 241번 지점에서 진입하고 247번에서 20 mm 아래로 내려간 뒤 1.5초 멈춥니다.

## 핵심 기능과 동작 원리

| 기능별 코드 | 처리 방식과 결과 |
| --- | --- |
| [경로 편집](waypoint_telep/scripts/waypoint_telep_ui.py#L1726-L1744) | 왼팔과 오른팔의 기준점을 따로 지정하고 구간별 속도와 시간을 조정합니다. |
| [중간점 생성](waypoint_telep/scripts/waypoint_curve_generator.py#L204-L374) | 기준점 사이를 보간해 로봇에 보내기 전에 경로 모양을 확인합니다. |
| [접촉 검증](verify_path.py#L24-L38) | 221–274번 구간을 기준 경로와 비교하고 공구 축, 삽입 깊이, 복귀 시 관절각을 검사합니다. |

**주요 기여** · 양팔 편집기와 보간 로직을 개선했습니다. 저장된 5,423개 지점으로 경로 일관성을 검사할 수 있으며, 실제 충돌 여유는 장비에서 따로 확인해야 합니다.

[아키텍처](#시스템-아키텍처) · [빠른 실행](#빠른-실행)

<a name="system-architecture"></a>

## 시스템 아키텍처

**한국어** · [English](README.en.md#system-architecture)

접근 경로만 바꾼 실험인지 확인하려면 드릴이 나사에 닿는 구간을 고정해야 합니다. 검증기는 직선 기준 경로와 변형 10개의 **221–274번 지점**을 대조하고, 삽입 깊이와 정지 시간도 확인합니다.

[![F2 · 접근 경로와 삽입 구간의 분리 검증](docs/architecture/system.ko.svg)](docs/architecture/system.ko.svg)

<details>
<summary>단계별 동작 설명</summary>

1. **경로 설계** · 양팔의 기준 자세와 구간별 속도·정지 시간을 정합니다. 곡선 생성기가 기준점 사이에 공구가 지나갈 자세를 채웁니다.
2. **관절 목표 생성** · 로봇이 각 자세를 만들 수 있도록 공구 자세를 관절각으로 바꿉니다. 비교 대상은 오른팔 직선 경로 1개와 변형 10개로, 각각 493개 지점입니다.
3. **접근과 삽입 분리** · `verify_path.py`는 앞부분이 서로 다른지 확인하고 221–274번 지점을 직선 기준과 대조합니다. 삽입 구간이 달라졌다면 같은 조건의 실험으로 볼 수 없습니다.
4. **삽입 동작 확인** · 241번 자세에서 축을 유지한 채 247번까지 20 mm 내려가 1.5초 멈추고 253번에서 원래 관절각으로 돌아와야 통과합니다. 이 검사는 파일 안의 경로만 평가합니다.

</details>

<details>
<summary>세부 처리 흐름 보기 · Mermaid</summary>

```mermaid
flowchart TB
    A(["Arm waypoints · waypoint_telep_ui.py"])
    B(["Timing controls · Speed scale · dwell"])
    C["waypoint_curve_generator.py · Interpolate between chosen poses"]
    D["Waypoint editor · Per-arm segment timing"]
    E["waypoint_telep_node.cpp · Convert tool poses to joint angles"]
    F[("Straight reference · 1 × 493 waypoints")]
    G[("Approach variants · 10 × 493 waypoints")]
    H{"verify_path.py · Are all approaches distinct and insertions equal?"}
    I(["Shared segment · Points 221–274 match"])
    J(["Insertion · 241 → 247 · 20 mm down"])
    K(["Pause and retract · 253 returns to pose 241"])
    classDef source fill:#f2f5f9,stroke:#728399,color:#2b435e,stroke-width:2px
    class A,B,F,G source
    classDef operation fill:#ebf4ff,stroke:#447bbc,color:#123f77,stroke-width:2px
    class C,D,E operation
    classDef decision fill:#fff5dc,stroke:#b7761a,color:#7a4505,stroke-width:2px
    class H decision
    classDef result fill:#e4f7f1,stroke:#238270,color:#085949,stroke-width:2px
    class I,J,K result
    A -->|"anchors"| C
    B -->|"timing"| D
    C -->|"poses"| E
    D -->|"speed · dwell"| E
    E -->|"baseline"| F
    E -->|"variants"| G
    F -->|"reference JSON"| H
    G -->|"candidate JSON"| H
    H -->|"exact match"| I
    H -->|"fixed axis"| J
    H -->|"after 1.5 s"| K
```

</details>

<details>
<summary>관련 소스와 인터페이스</summary>

[`waypoint_telep_ui.py`](waypoint_telep/scripts/waypoint_telep_ui.py) · [`waypoint_curve_generator.py`](waypoint_telep/scripts/waypoint_curve_generator.py) · [`verify_path.py`](verify_path.py)

</details>

## 빠른 실행

<details>
<summary>이 브랜치 내려받기</summary>

```bash
git clone --branch main --single-branch https://github.com/KIM-WAN-TAE/f2-screw-insertion.git
cd f2-screw-insertion
```

</details>

**Python 3.12** · 저장소 루트에서 실행합니다.

```bash
python3 verify_path.py
```

각 493점으로 구성된 11개 경로에서 221–274번 구간이 일치하며 깊이 20.00 mm, 정지 1.50초를 확인합니다.

### 실제 구동 조건과 순서

ROS 2 작업 공간에 `ffw_bringup`, KDL 및 [패키지 의존성](waypoint_telep/package.xml)을 준비합니다. 아래 명령은 로봇 명령 발행을 끈 채 미리보기를 엽니다. 관절 경로 계산에는 로봇 상태와 TF가 필요합니다.

```bash
colcon build --packages-select waypoint_telep
source install/setup.bash
ros2 launch waypoint_telep waypoint_telep.launch.py publish_enabled:=false ui_host:=127.0.0.1
```

## 실험 기록

[![F2 approach paths and shared insertion segment](trajectories/final_path_comparison.png)](trajectories/final_path_comparison.png)

## 작업 범위와 전체 코드 지도

이 레포지토리는 단순한 waypoint 생성 결과만 모아 둔 저장소가 아닙니다. F2
나사 삽입 작업의 원본 구현은 [AI Worker `rl_intern` 브랜치](https://github.com/KIM-WAN-TAE/ai_worker/tree/rl_intern)와
[Cyclo Intelligence `feature/rl_playground_simplify` 브랜치](https://github.com/KIM-WAN-TAE/cyclo_intelligence/tree/feature/rl_playground_simplify)에
있고, 이 레포지토리는 경로 계획·편집·검증을 재현 가능한 형태로 정리한
포트폴리오 뷰입니다.

| 영역 | 주요 코드 | 작업 내용 |
|---|---|---|
| 명령·작업 초기화 | [AI Worker `rl_intern`](https://github.com/KIM-WAN-TAE/ai_worker/tree/rl_intern) | F2 작업용 waypoint planning UI와 packing initial pose를 연결하고 작업 시작 조건을 정리 |
| 경로 편집 UI | [`waypoint_telep_ui.py`](waypoint_telep/scripts/waypoint_telep_ui.py), [`web/`](waypoint_telep/web/) | 양팔 원본 지점, 보간점, 속도와 구간 시간을 편집·미리보기 |
| 곡선·관절 계획 | [`waypoint_curve_generator.py`](waypoint_telep/scripts/waypoint_curve_generator.py), [`waypoint_telep_node.cpp`](waypoint_telep/src/waypoint_telep_node.cpp) | 접근 경로를 변형하고 Cartesian waypoint를 관절 경로로 변환 |
| 작업 데이터 | [`trajectories/`](trajectories/) | 직선 기준 1개와 접근 변형 10개의 20초 trajectory 및 핵심 waypoint 보관 |
| 오프라인 검증 | [`verify_path.py`](verify_path.py), [`waypoint_telep/test/`](waypoint_telep/test/) | 5,423개 지점의 공통 구간, 20 mm 삽입, 대기·복귀, UI와 곡선 생성 로직 검사 |
| 학습·추론 연계 | [Cyclo `feature/rl_playground_simplify`](https://github.com/KIM-WAN-TAE/cyclo_intelligence/tree/feature/rl_playground_simplify) | TT-RTC inference, RLT training, 카메라 preview를 포함한 상위 작업 흐름과 연결 |

전체 흐름은 `UI → 경로 생성 → 관절 계획 → trajectory 저장 → 오프라인 검증
→ 로봇 작업 초기화`입니다. 실제 하드웨어 실행은 원본 ROS 2 workspace와
기구 보정이 필요하며, 이 레포지토리는 장비 없이 재현할 수 있는 계획·데이터·
로직 검증 범위를 담당합니다.

## 경로를 바꿔도 유지해야 하는 조건

| 지점 번호 | 동작 | 검증 기준 |
|---|---|---|
| 221–274 | 공통 구간 | 11개 파일에서 자세, 관절값, 속도 배율과 대기가 일치 |
| 241 → 247 | 삽입 | 기준 프레임의 X·Y와 공구 자세를 유지하고 Z축으로 20 mm 하강 |
| 247 → 253 | 대기와 복귀 | 1.5초 대기 후 241번의 관절값으로 복귀 |

[주요 좌표](trajectories/key_waypoints.csv)와 [원본 검증 기록](trajectories/README.txt)의 번호는 1부터 시작합니다. 좌표 기준은 `arm_base_link`, 공구 끝은 `end_effector_r_link`입니다. 기록된 20초는 첫 지점 정렬을 마친 뒤부터 측정한 계획 시간입니다.

## 장비 없이 검증하기

Python 표준 라이브러리로 11개 파일의 5,423개 지점을 읽습니다. 접근 경로가 서로 다른지, 삽입 깊이와 공통 구간이 유지되는지 검사합니다. 저장 좌표를 검사하므로 충돌 여유, 실물 정밀도와 체결 성공률은 별도 시험이 필요합니다.

## 구현 살펴보기

- [경로 편집기](waypoint_telep/scripts/waypoint_telep_ui.py)에서 팔별 원본 지점과 보간점을 구분합니다.
- [곡선 생성기](waypoint_telep/scripts/waypoint_curve_generator.py)가 접근 구간을 변형하고 [C++ 플래너](waypoint_telep/src/waypoint_telep_node.cpp)가 관절 경로를 계산합니다.
- [검증 코드](verify_path.py)가 저장된 경로를 직선 기준 경로와 대조합니다. Ubuntu 24.04에서 `python3-pykdl python3-numpy python3-pytest`를 설치하면 `/usr/bin/python3 -m pytest -q waypoint_telep/test/test_curve_generator.py`로 곡선 생성도 검사할 수 있습니다.

실물 연동은 [원본 ROS 2 작업공간](SOURCES.md)과 해당 기구에 맞는 보정이 필요합니다. [팀의 체결 실험](https://github.com/ROBOTIS-GIT/docs/pull/136)은 별도 기록입니다.
