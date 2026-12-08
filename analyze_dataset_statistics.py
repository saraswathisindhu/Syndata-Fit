
import json
import math
import pandas as pd

from pathlib import Path
from collections import defaultdict

# ==================================================
# SYNDATA-FIT: COMPLETE DATASET STATISTICS
# READ-ONLY ANALYSIS - ORIGINAL DATA IS NOT MODIFIED
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent

DATASET_DIR = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

MANIFEST_PATH = PROJECT_DIR / "master_manifest_v2.csv"

OUTPUT_DIR = PROJECT_DIR / "dataset_analysis_v3"
OUTPUT_DIR.mkdir(exist_ok=True)

# ==================================================
# LOAD MANIFEST
# ==================================================

df = pd.read_csv(MANIFEST_PATH)

print("\n========== SYNDATA-FIT DATASET ANALYSIS V2 ==========")
print("Total manifest records:", len(df))

# ==================================================
# STORAGE
# ==================================================

action_stats = defaultdict(lambda: {
    "frames": 0,
    "total_keypoints": 0,
    "visible": 0,
    "invisible": 0,
    "invalid": 0,
    "missing_files": 0
})

joint_stats = defaultdict(lambda: {
    "total": 0,
    "visible": 0,
    "invisible": 0,
    "invalid": 0
})

coordinate_values = defaultdict(list)

frame_motion = defaultdict(list)

errors = []
warnings = []

# ==================================================
# PROCESS ANNOTATIONS
# ==================================================

for _, row in df.iterrows():

    action = str(row["action"])
    frame = int(row["frame"])

    annotation_path = DATASET_DIR / str(row["annotation"])

    stats = action_stats[action]
    stats["frames"] += 1

    if not annotation_path.exists():

        stats["missing_files"] += 1

        errors.append(
            f"{action} frame {frame}: Missing annotation file"
        )

        continue

    try:

        with open(annotation_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        # Support both annotation formats
        joints = data.get("keypoints")

        if joints is None:
            joints = data.get("joints")

        if not isinstance(joints, dict) or not joints:

            errors.append(
                f"{action} frame {frame}: No valid joints/keypoints dictionary"
            )

            continue

        stats["total_keypoints"] += len(joints)

        for joint_name, joint_data in joints.items():

            joint_key = (action, joint_name)

            joint_stats[joint_key]["total"] += 1

            try:

                coords_2d = joint_data["2d"]
                coords_3d = joint_data["3d"]
                in_frame = joint_data["in_frame"]

                if len(coords_2d) != 2:
                    raise ValueError("2D coordinates must contain 2 values")

                if len(coords_3d) != 3:
                    raise ValueError("3D coordinates must contain 3 values")

                if not isinstance(in_frame, bool):
                    raise ValueError("in_frame must be Boolean")

                values = coords_2d + coords_3d

                if not all(
                    isinstance(value, (int, float))
                    and not isinstance(value, bool)
                    and math.isfinite(value)
                    for value in values
                ):
                    raise ValueError("Non-finite or invalid coordinate")

                x2d, y2d = coords_2d
                x3d, y3d, z3d = coords_3d

                # 2D coordinates should be normalized
                if not (0 <= x2d <= 1 and 0 <= y2d <= 1):
                    warnings.append(
                        f"{action} frame {frame} {joint_name}: "
                        f"2D coordinate outside [0,1]: {coords_2d}"
                    )

                # Visibility statistics
                if in_frame:

                    stats["visible"] += 1
                    joint_stats[joint_key]["visible"] += 1

                else:

                    stats["invisible"] += 1
                    joint_stats[joint_key]["invisible"] += 1

                # Store coordinate values
                for axis, value in zip(
                    ["x2d", "y2d", "x3d", "y3d", "z3d"],
                    values
                ):

                    coordinate_values[(action, axis)].append(float(value))

            except (KeyError, TypeError, ValueError) as error:

                stats["invalid"] += 1
                joint_stats[joint_key]["invalid"] += 1

                errors.append(
                    f"{action} frame {frame}, joint {joint_name}: {error}"
                )

    except Exception as error:

        errors.append(
            f"{action} frame {frame}: {error}"
        )

# ==================================================
# ACTION SUMMARY
# ==================================================

action_rows = []

print("\n========== ACTION SUMMARY ==========")

for action, stats in sorted(action_stats.items()):

    total = stats["total_keypoints"]
    visible = stats["visible"]

    visibility = (
        visible / total * 100
        if total else 0
    )

    print(f"\nAction: {action}")
    print("Frames:", stats["frames"])
    print("Total keypoints:", total)
    print("Visible:", visible)
    print("Invisible:", stats["invisible"])
    print("Invalid:", stats["invalid"])
    print("Missing files:", stats["missing_files"])
    print(f"Visibility: {visibility:.2f}%")

    action_rows.append({
        "action": action,
        "frames": stats["frames"],
        "total_keypoints": total,
        "visible": visible,
        "invisible": stats["invisible"],
        "invalid": stats["invalid"],
        "missing_files": stats["missing_files"],
        "visibility_percent": round(visibility, 2)
    })

# ==================================================
# JOINT VISIBILITY
# ==================================================

joint_rows = []

print("\n========== JOINT VISIBILITY ==========")

for (action, joint), stats in sorted(joint_stats.items()):

    total = stats["total"]
    visible = stats["visible"]

    percentage = visible / total * 100 if total else 0

    print(
        f"{action:15} | {joint:18} | "
        f"{visible:3}/{total:3} | {percentage:.2f}%"
    )

    joint_rows.append({
        "action": action,
        "joint": joint,
        "total": total,
        "visible": visible,
        "invisible": stats["invisible"],
        "invalid": stats["invalid"],
        "visibility_percent": round(percentage, 2)
    })

# ==================================================
# COORDINATE STATISTICS
# ==================================================

coordinate_rows = []

print("\n========== COORDINATE STATISTICS ==========")

for (action, axis), values in sorted(coordinate_values.items()):

    if not values:
        continue

    minimum = min(values)
    maximum = max(values)
    average = sum(values) / len(values)

    print(
        f"{action:15} | {axis:5} | "
        f"Min: {minimum:10.5f} | "
        f"Max: {maximum:10.5f} | "
        f"Mean: {average:10.5f}"
    )

    coordinate_rows.append({
        "action": action,
        "axis": axis,
        "minimum": minimum,
        "maximum": maximum,
        "mean": average,
        "coordinate_count": len(values)
    })

# ==================================================
# FRAME-TO-FRAME MOTION
# Calculate mean joint displacement per frame.
# Different actions are processed independently.
# ==================================================

motion_rows = []

print("\n========== FRAME-TO-FRAME MOTION ==========")

for action in sorted(df["action"].unique()):

    action_rows_df = df[
        df["action"] == action
    ].sort_values("frame")

    previous_positions = None

    for _, row in action_rows_df.iterrows():

        frame = int(row["frame"])

        annotation_path = DATASET_DIR / str(row["annotation"])

        if not annotation_path.exists():
            previous_positions = None
            continue

        try:

            with open(annotation_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            joints = data.get("keypoints")

            if joints is None:
                joints = data.get("joints", {})

            current_positions = {}

            for name, joint in joints.items():

                if not joint.get("in_frame", False):
                    continue

                coords = joint.get("3d")

                if (
                    isinstance(coords, list)
                    and len(coords) == 3
                    and all(
                        isinstance(v, (int, float))
                        and not isinstance(v, bool)
                        and math.isfinite(v)
                        for v in coords
                    )
                ):

                    current_positions[name] = coords

            if previous_positions is not None:

                displacements = []

                for name in current_positions:

                    if name in previous_positions:

                        old = previous_positions[name]
                        new = current_positions[name]

                        distance = math.sqrt(
                            (new[0] - old[0]) ** 2
                            + (new[1] - old[1]) ** 2
                            + (new[2] - old[2]) ** 2
                        )

                        displacements.append(distance)

                if displacements:

                    mean_motion = sum(displacements) / len(displacements)

                    motion_rows.append({
                        "action": action,
                        "frame": frame,
                        "mean_joint_displacement": mean_motion,
                        "joint_pairs_compared": len(displacements)
                    })

            previous_positions = current_positions

        except Exception as error:

            warnings.append(
                f"{action} frame {frame}: Motion analysis issue: {error}"
            )

# ==================================================
# SAVE REPORTS
# ==================================================

pd.DataFrame(action_rows).to_csv(
    OUTPUT_DIR / "action_statistics.csv",
    index=False
)

pd.DataFrame(joint_rows).to_csv(
    OUTPUT_DIR / "joint_visibility_statistics.csv",
    index=False
)

pd.DataFrame(coordinate_rows).to_csv(
    OUTPUT_DIR / "coordinate_statistics.csv",
    index=False
)

pd.DataFrame(motion_rows).to_csv(
    OUTPUT_DIR / "frame_motion_statistics.csv",
    index=False
)

with open(
    OUTPUT_DIR / "analysis_errors.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(errors) if errors else "No errors found.")

with open(
    OUTPUT_DIR / "analysis_warnings.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(warnings) if warnings else "No warnings found.")

# ==================================================
# FINAL REPORT
# ==================================================

print("\n========== FINAL REPORT ==========")

print("Total frames:", len(df))
print("Actions:", df["action"].nunique())
print("Total joint visibility records:", sum(
    item["total"] for item in joint_stats.values()
))

print("Errors:", len(errors))
print("Warnings:", len(warnings))

print("\nReports saved in:")
print(OUTPUT_DIR)

if errors:
    print("\nReview analysis_errors.txt")
else:
    print("\nSUCCESS: All annotation files were processed.")

print("\nDataset analysis completed.")
