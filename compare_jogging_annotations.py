
import json
import math
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JOGGING - ORIGINAL vs V2 COMPARISON
# READ-ONLY COMPARISON
# ==========================================

ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ORIGINAL_FOLDER = (
    ROOT / "jogging" / "annotations_camera_test"
)

CORRECTED_FOLDER = (
    ROOT / "jogging" / "annotations_camera_test_v2"
)

TOTAL_FRAMES = 100

KEYPOINTS = [
    "head",
    "neck",
    "left_shoulder",
    "right_shoulder",
    "left_elbow",
    "right_elbow",
    "left_wrist",
    "right_wrist",
    "left_hip",
    "right_hip",
    "left_knee",
    "right_knee",
    "left_ankle",
    "right_ankle",
    "left_toe",
    "right_toe",
    "hips",
]

# ==========================================
# INITIAL CHECKS
# ==========================================

for folder in [ORIGINAL_FOLDER, CORRECTED_FOLDER]:

    if not folder.exists():
        raise FileNotFoundError(
            f"Folder not found: {folder}"
        )

# ==========================================
# COMPARISON COUNTERS
# ==========================================

compared_frames = 0
compared_keypoints = 0

three_d_differences = []
two_d_differences = []

visibility_changes = 0
missing_items = []

# ==========================================
# COMPARE ALL FRAMES
# ==========================================

print("\n========== SYNDATA-FIT COMPARISON ==========")

for frame in range(1, TOTAL_FRAMES + 1):

    filename = f"frame_{frame:04d}.json"

    original_path = ORIGINAL_FOLDER / filename
    corrected_path = CORRECTED_FOLDER / filename

    if not original_path.exists():
        missing_items.append(
            f"Original missing: {filename}"
        )
        continue

    if not corrected_path.exists():
        missing_items.append(
            f"V2 missing: {filename}"
        )
        continue

    try:
        with original_path.open(
            "r", encoding="utf-8"
        ) as file:
            original = json.load(file)

        with corrected_path.open(
            "r", encoding="utf-8"
        ) as file:
            corrected = json.load(file)

    except Exception as error:
        missing_items.append(
            f"{filename}: read error: {error}"
        )
        continue

    original_joints = original.get("joints", {})
    corrected_joints = corrected.get("joints", {})

    frame_complete = True

    for name in KEYPOINTS:

        if (
            name not in original_joints
            or name not in corrected_joints
        ):
            missing_items.append(
                f"{filename}: missing keypoint {name}"
            )
            frame_complete = False
            continue

        old = original_joints[name]
        new = corrected_joints[name]

        try:
            old_3d = old["3d"]
            new_3d = new["3d"]

            old_2d = old["2d"]
            new_2d = new["2d"]

            if (
                len(old_3d) != 3
                or len(new_3d) != 3
                or len(old_2d) != 2
                or len(new_2d) != 2
            ):
                raise ValueError("Invalid coordinate dimensions")

            if not all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in old_3d + new_3d + old_2d + new_2d
            ):
                raise ValueError("Invalid numeric coordinates")

            # Euclidean 3D difference
            diff_3d = math.sqrt(
                sum(
                    (float(a) - float(b)) ** 2
                    for a, b in zip(old_3d, new_3d)
                )
            )

            # Euclidean 2D difference
            diff_2d = math.sqrt(
                sum(
                    (float(a) - float(b)) ** 2
                    for a, b in zip(old_2d, new_2d)
                )
            )

            three_d_differences.append(diff_3d)
            two_d_differences.append(diff_2d)

            if old.get("in_frame") != new.get("in_frame"):
                visibility_changes += 1

            compared_keypoints += 1

        except (KeyError, TypeError, ValueError) as error:
            missing_items.append(
                f"{filename}: {name}: {error}"
            )
            frame_complete = False

    if frame_complete:
        compared_frames += 1

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== COMPARISON REPORT ==========")

print("Expected frames:", TOTAL_FRAMES)
print("Compared complete frames:", compared_frames)
print("Compared keypoints:", compared_keypoints)

print("\n--- 3D Coordinate Differences ---")

if three_d_differences:

    print(
        "Average 3D difference:",
        round(
            sum(three_d_differences)
            / len(three_d_differences),
            6
        )
    )

    print(
        "Maximum 3D difference:",
        round(max(three_d_differences), 6)
    )

print("\n--- 2D Coordinate Differences ---")

if two_d_differences:

    print(
        "Average 2D difference:",
        round(
            sum(two_d_differences)
            / len(two_d_differences),
            6
        )
    )

    print(
        "Maximum 2D difference:",
        round(max(two_d_differences), 6)
    )

print("\nVisibility flag changes:", visibility_changes)

print("Comparison issues:", len(missing_items))

if missing_items:
    print("\n--- Issues ---")

    for item in missing_items:
        print(item)

print("\n========== FINAL STATUS ==========")

if (
    compared_frames == TOTAL_FRAMES
    and compared_keypoints == TOTAL_FRAMES * len(KEYPOINTS)
    and not missing_items
):
    print("PASS: All 100 frames compared successfully.")
else:
    print("CHECK REQUIRED: Comparison is incomplete.")

print("==================================")
