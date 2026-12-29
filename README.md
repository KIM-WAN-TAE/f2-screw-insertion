**한국어** · [English](README.en.md)　·　[원본 커밋과 라이선스](SOURCES.md) · [자동 검증](.github/workflows/offline.yml)

# F2 · 드릴 나사 삽입 경로 설계

접근 경로가 달라져도 드릴 끝이 같은 축을 따라 내려가도록 설계했습니다. 저는 양팔 경로 편집과 보간을 개선하고 **직선 기준 경로 1개와 변형 경로 10개**의 삽입 구간을 비교했습니다.

[![F2 approach paths and shared insertion segment](trajectories/final_path_comparison.png)](trajectories/final_path_comparison.png)

## 경로를 바꿔도 유지해야 하는 조건

| 지점 번호 | 동작 | 검증 기준 |
|---|---|---|
| 221–274 | 공통 구간 | 11개 파일에서 자세, 관절값, 속도 배율과 대기가 일치 |
| 241 → 247 | 삽입 | 기준 프레임의 X·Y와 공구 자세를 유지하고 Z축으로 20 mm 하강 |
| 247 → 253 | 대기와 복귀 | 1.5초 대기 후 241번의 관절값으로 복귀 |

[주요 좌표](trajectories/key_waypoints.csv)와 [원본 검증 기록](trajectories/README.txt)의 번호는 1부터 시작합니다. 좌표 기준은 `arm_base_link`, 공구 끝은 `end_effector_r_link`입니다. 기록된 20초는 첫 지점 정렬을 마친 뒤부터 측정한 계획 시간입니다.

## 장비 없이 검증하기

```bash
python3 verify_path.py
```

Python 표준 라이브러리로 11개 파일의 5,423개 지점을 읽습니다. 접근 경로가 서로 다른지, 삽입 깊이와 공통 구간이 유지되는지 검사합니다. 저장 좌표를 검사하므로 충돌 여유, 실물 정밀도와 체결 성공률은 별도 시험이 필요합니다.

[![F2 planning and offline checks](docs/architecture/system.svg)](docs/architecture/system.svg)

## 구현 살펴보기

- [경로 편집기](waypoint_telep/scripts/waypoint_telep_ui.py)에서 팔별 원본 지점과 보간점을 구분합니다.
- [곡선 생성기](waypoint_telep/scripts/waypoint_curve_generator.py)가 접근 구간을 변형하고 [C++ 플래너](waypoint_telep/src/waypoint_telep_node.cpp)가 관절 경로를 계산합니다.
- [검증 코드](verify_path.py)가 저장된 경로를 직선 기준 경로와 대조합니다. Ubuntu 24.04에서 `python3-pykdl python3-numpy python3-pytest`를 설치하면 `/usr/bin/python3 -m pytest -q waypoint_telep/test/test_curve_generator.py`로 곡선 생성도 검사할 수 있습니다.

실물 연동은 [원본 ROS 2 작업공간](SOURCES.md)과 해당 기구에 맞는 보정이 필요합니다. [팀의 체결 실험](https://github.com/ROBOTIS-GIT/docs/pull/136)은 별도 기록입니다.
