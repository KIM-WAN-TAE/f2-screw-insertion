[한국어](README.md) · **English**　·　[Source history](SOURCES.md) · [Checks](.github/workflows/offline.yml)

# F2 · Planning a drill approach for screw insertion

I wanted to vary how the drill approached the screw while keeping the contact motion fixed. I worked on bimanual waypoint editing and interpolation, then compared **one straight reference with ten approach variants**.

[![F2 approach paths and shared insertion segment](trajectories/final_path_comparison.png)](trajectories/final_path_comparison.png)

## Full task scope and code map

This repository is not only a waypoint generator or a collection of saved
paths. The original F2 task work lives in the [AI Worker `rl_intern` branch](https://github.com/KIM-WAN-TAE/ai_worker/tree/rl_intern)
and the [Cyclo Intelligence `feature/rl_playground_simplify` branch](https://github.com/KIM-WAN-TAE/cyclo_intelligence/tree/feature/rl_playground_simplify).
This repository is the reproducible portfolio view of the planning, editing,
and validation part of that full task.

| Area | Main code | What I worked on |
|---|---|---|
| Command and task initialization | [AI Worker `rl_intern`](https://github.com/KIM-WAN-TAE/ai_worker/tree/rl_intern) | Connected the F2 waypoint-planning UI and packing initial pose to the task start conditions |
| Path-editing UI | [`waypoint_telep_ui.py`](waypoint_telep/scripts/waypoint_telep_ui.py), [`web/`](waypoint_telep/web/) | Edited and previewed bimanual anchors, interpolated points, speed scales, and segment timing |
| Curve and joint planning | [`waypoint_curve_generator.py`](waypoint_telep/scripts/waypoint_curve_generator.py), [`waypoint_telep_node.cpp`](waypoint_telep/src/waypoint_telep_node.cpp) | Generated approach variants and converted Cartesian waypoints into joint paths |
| Task data | [`trajectories/`](trajectories/) | Stored one straight reference, ten approach variants, and the key waypoints for the 20-second task |
| Offline validation | [`verify_path.py`](verify_path.py), [`waypoint_telep/test/`](waypoint_telep/test/) | Checked 5,423 points, the common segment, 20 mm insertion, dwell/retract behavior, UI, and curve generation |
| Learning and inference context | [Cyclo `feature/rl_playground_simplify`](https://github.com/KIM-WAN-TAE/cyclo_intelligence/tree/feature/rl_playground_simplify) | Connected the task to the larger TT-RTC inference, RLT training, and camera-preview workflow |

The complete F2 flow is `UI → path generation → joint planning → trajectory
storage → offline validation → robot task initialization`. Physical execution
still needs the upstream ROS 2 workspace and rig calibration; this repository
covers the equipment-free planning, data, and logic checks.

## What stays fixed

| Waypoints | Motion | Acceptance criterion |
|---|---|---|
| 221–274 | Common segment | Poses, joint angles, speed scales and dwell times match across all 11 files. |
| 241 → 247 | Insertion | Lower the tool 20 mm along negative Z with fixed X, Y and orientation. |
| 247 → 253 | Dwell and retract | Wait 1.5 s, then return to the joint configuration at 241. |

The [key poses](trajectories/key_waypoints.csv) and [planning notes](trajectories/README.txt) use one-based indices. Positions refer to `end_effector_r_link` in `arm_base_link`. The planned 20 seconds start after alignment with the first waypoint.

## Check all paths offline

```bash
python3 verify_path.py
```

The standard-library check reads 5,423 saved waypoints. It compares the approaches, common segment, tool axis, depth and return pose. Collision clearance, physical accuracy and fastening success require separate measurements.

## System architecture

The planner varies the approach while preserving the insertion stroke. The offline checker compares saved right-arm files and does not operate the robot.

[![F2 waypoint planning and trajectory checks](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["Arm anchors · waypoint_telep_ui.py"])
    B(["Timing controls · Speed scale · dwell"])
    C["waypoint_curve_generator.py · Interpolate Cartesian waypoints"]
    D["Waypoint editor · Per-arm segment timing"]
    E["waypoint_telep_node.cpp · Cartesian targets → joint path"]
    F[("Straight reference · 1 × 493 waypoints")]
    G[("Approach variants · 10 × 493 waypoints")]
    H{"verify_path.py · 11 distinct approaches · 5,423 points"}
    I(["Shared segment · 221–274 · all fields equal"])
    J(["Insertion · 241 → 247 · Z −20 mm"])
    K(["Dwell and retract · 1.5 s · q₂₅₃ = q₂₄₁"])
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
    H -->|"return pose"| K
```

</details>

## Follow the implementation

- The [editor](waypoint_telep/scripts/waypoint_telep_ui.py) distinguishes operator-defined anchors from interpolated points for each arm.
- The [curve generator](waypoint_telep/scripts/waypoint_curve_generator.py) varies the approach. The [C++ planner](waypoint_telep/src/waypoint_telep_node.cpp) computes the joint path.
- The [offline check](verify_path.py) compares each saved trajectory against the straight reference. For geometry tests on Ubuntu 24.04, install `python3-pykdl python3-numpy python3-pytest` and run `/usr/bin/python3 -m pytest -q waypoint_telep/test/test_curve_generator.py`.

Hardware integration needs the [upstream ROS 2 workspace](SOURCES.md) and rig calibration. The [team fastening study](https://github.com/ROBOTIS-GIT/docs/pull/136) documents the separate hardware experiment.
