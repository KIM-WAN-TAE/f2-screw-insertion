"""Check the saved F2 approach variants without ROS, IK or hardware."""
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent / "trajectories"


def load_path(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    points = record["waypoints"]
    if (record["schema"] != "ai_worker_waypoints/v1" or record["arm"] != "right"
            or len(points) != 493):
        raise ValueError(f"{path.name}: unexpected trajectory format")
    for index, point in enumerate(points, 1):
        for key, size in (("position_m", 3), ("orientation_xyzw", 4),
                          ("joint_positions_rad", 8)):
            values = point[key]
            if len(values) != size or not all(math.isfinite(x) for x in values):
                raise ValueError(f"{path.name}: invalid {key} at {index}")
    return points


def check_insertion(points, reference):
    # The operator UI uses one-based indices. Both endpoints are inclusive.
    if points[220:274] != reference[220:274]:
        raise ValueError("The shared segment 221–274 changed")
    entry, bottom, exit_pose = (points[i - 1] for i in (241, 247, 253))
    if entry["joint_positions_rad"] != exit_pose["joint_positions_rad"]:
        raise ValueError("Return joint configuration changed")
    for p in points[219:275]:
        if (math.dist(p["position_m"][:2], entry["position_m"][:2]) > 1e-9 or
                math.dist(p["orientation_xyzw"], entry["orientation_xyzw"]) > 1e-9):
            raise ValueError("The saved tool axis moved during insertion")
    depth_mm = (entry["position_m"][2] - bottom["position_m"][2]) * 1000
    if not math.isclose(depth_mm, 20.0, abs_tol=1e-6) or bottom["dwell_s"] != 1.5:
        raise ValueError("Unexpected insertion depth or dwell")
    return depth_mm


def main():
    baseline = load_path(DATA / "right_baseline_straight_20s.json")
    paths = [baseline] + [
        load_path(DATA / f"right_common_insertion_{i:02d}_20s.json")
        for i in range(1, 11)
    ]
    for points in paths:
        depth = check_insertion(points, baseline)
    distinct = {tuple(tuple(p["position_m"]) for p in path[:219]) for path in paths}
    if len(distinct) != len(paths):
        raise ValueError("Duplicate approach trajectory")
    print(f"{len(distinct)} distinct approaches × {len(baseline)} points")
    print(f"Shared segment 221–274 | depth {depth:.2f} mm | dwell 1.50 s")


if __name__ == "__main__":
    main()
