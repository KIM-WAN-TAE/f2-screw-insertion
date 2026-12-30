[한국어](README.md) · **English**　·　[Source history](SOURCES.md) · [Checks](.github/workflows/offline.yml)

# F2 · Planning a drill approach for screw insertion

## When to use it

Use this planner to approach the same screw from different directions. It varies the approach while holding the contact motion fixed, so each trial changes one part of the task.

> **Example** · The set contains one straight reference and ten variants. All enter at waypoint 241, reach 20 mm below it at 247 and dwell for 1.5 seconds.

## How it works

| Source by feature | What the code does |
| --- | --- |
| [Edit](waypoint_telep/scripts/waypoint_telep_ui.py#L1726-L1744) | Place anchors for each arm and set segment speed and timing. |
| [Interpolate](waypoint_telep/scripts/waypoint_curve_generator.py#L204-L374) | Generate intermediate targets between anchors and preview the path before publication. |
| [Verify](verify_path.py#L24-L38) | Compare waypoints 221–274 with the reference, then check the tool axis, depth and return joint angles. |

**My contribution** · I improved the bimanual editor and interpolation. The 5,423 saved points support consistency checks. Physical clearance still needs a workcell test.

[Architecture](#system-architecture) · [Quick start](#quick-start)

## System architecture

[한국어](README.md#시스템-아키텍처) · **English**

To isolate the effect of the approach, the drill must follow the same contact path in every trial. The verifier compares **waypoints 221–274** in ten variants against the straight reference and checks insertion depth and dwell time.

[![F2 · Checking the approach and insertion separately](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>How each step works</summary>

1. **Design the path** · Set anchor poses, speed and dwell time for each arm. The curve generator interpolates the tool poses between anchors.
2. **Generate joint targets** · Convert tool poses to joint angles. The comparison set contains one straight right-arm path and ten variants, each with 493 waypoints.
3. **Isolate the approach** · The verifier checks that approaches differ and compares points 221–274 against the straight reference. A changed contact segment would confound the comparison.
4. **Check the stroke** · From point 241 the drill must descend 20 mm on a fixed axis to 247, dwell for 1.5 seconds and regain its entry joint angles at 253. This check evaluates saved trajectories only.

</details>

<details>
<summary>View detailed flow · Mermaid</summary>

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
    classDef source fill:#f3f7fb,stroke:#96b9de,color:#18324e,stroke-width:2px
    class A,B,F,G source
    classDef operation fill:#e0eaf5,stroke:#709fd2,color:#18324e,stroke-width:2px
    class C,D,E operation
    classDef decision fill:#bdd3ea,stroke:#3c7bbe,color:#162d46,stroke-width:2px
    class H decision
    classDef result fill:#22466d,stroke:#22466d,color:#ffffff,stroke-width:2px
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
<summary>Source files</summary>

[`waypoint_telep_ui.py`](waypoint_telep/scripts/waypoint_telep_ui.py) · [`waypoint_curve_generator.py`](waypoint_telep/scripts/waypoint_curve_generator.py) · [`verify_path.py`](verify_path.py)

</details>

## Quick start

<details>
<summary>Get this branch</summary>

```bash
git clone --branch main --single-branch https://github.com/KIM-WAN-TAE/f2-screw-insertion.git
cd f2-screw-insertion
```

</details>

**Python 3.12** · From the repository root

```bash
python3 verify_path.py
```

All 11 paths contain 493 points. Waypoints 221–274 match, with a 20.00 mm stroke and 1.50 s dwell.

### Run the full workflow

Use a ROS 2 workspace with `ffw_bringup`, KDL and the dependencies listed in [package.xml](waypoint_telep/package.xml). This starts the local preview with publishing disabled. Joint planning needs the robot state and TF tree.

```bash
colcon build --packages-select waypoint_telep
source install/setup.bash
ros2 launch waypoint_telep waypoint_telep.launch.py publish_enabled:=false ui_host:=127.0.0.1
```

## Demonstration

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

The standard-library check reads 5,423 saved waypoints. It compares the approaches, common segment, tool axis, depth and return pose. Collision clearance, physical accuracy and fastening success require separate measurements.

## Follow the implementation

- The [editor](waypoint_telep/scripts/waypoint_telep_ui.py) distinguishes operator-defined anchors from interpolated points for each arm.
- The [curve generator](waypoint_telep/scripts/waypoint_curve_generator.py) varies the approach. The [C++ planner](waypoint_telep/src/waypoint_telep_node.cpp) computes the joint path.
- The [offline check](verify_path.py) compares each saved trajectory against the straight reference. For geometry tests on Ubuntu 24.04, install `python3-pykdl python3-numpy python3-pytest` and run `/usr/bin/python3 -m pytest -q waypoint_telep/test/test_curve_generator.py`.

Hardware integration needs the [upstream ROS 2 workspace](SOURCES.md) and rig calibration. The [team fastening study](https://github.com/ROBOTIS-GIT/docs/pull/136) documents the separate hardware experiment.
