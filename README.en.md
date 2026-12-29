[한국어](README.md) · **English**　·　[Source history](SOURCES.md) · [Checks](.github/workflows/offline.yml)

# F2 · Planning a drill approach for screw insertion

I wanted to vary how the drill approached the screw while keeping the contact motion fixed. I worked on bimanual waypoint editing and interpolation, then compared **one straight reference with ten approach variants**.

[![F2 approach paths and shared insertion segment](trajectories/final_path_comparison.png)](trajectories/final_path_comparison.png)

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

[![F2 planning and offline checks](docs/architecture/system.svg)](docs/architecture/system.svg)

## Follow the implementation

- The [editor](waypoint_telep/scripts/waypoint_telep_ui.py) distinguishes operator-defined anchors from interpolated points for each arm.
- The [curve generator](waypoint_telep/scripts/waypoint_curve_generator.py) varies the approach. The [C++ planner](waypoint_telep/src/waypoint_telep_node.cpp) computes the joint path.
- The [offline check](verify_path.py) compares each saved trajectory against the straight reference. For geometry tests on Ubuntu 24.04, install `python3-pykdl python3-numpy python3-pytest` and run `/usr/bin/python3 -m pytest -q waypoint_telep/test/test_curve_generator.py`.

Hardware integration needs the [upstream ROS 2 workspace](SOURCES.md) and rig calibration. The [team fastening study](https://github.com/ROBOTIS-GIT/docs/pull/136) documents the separate hardware experiment.
