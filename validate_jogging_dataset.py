
import json
import math
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JOGGING DATASET VALIDATION
# FINAL 17-KEYPOINT VERSION
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jogging"
IMAGE_FOLDER = ACTION_FOLDER / "images"
ANNOTATION_FOLDER = ACTION_FOLDER / "annotations_camera_test"
VISUALIZATION_FOLDER = ACTION_FOLDER / "visualizations_camera_test"

EXPECTED_FRAMES = 100

EXPECTED_KEYPOINTS = {
    "head", "neck",
    "left_shoulder", "right_shoulder",
    "left_elbow", "right_elbow",
    "left_wrist", "right_wrist",
    "left_hip", "right_hip",
    "left_knee", "right_knee",
    "left_ankle", "right_ankle",
    "left_toe", "right_toe",
    "hips"
}

errors = []
valid_frames = 0

print("\n========== JOGGING DATASET VALIDATION ==========")

for folder in [
    IMAGE_FOLDER,
    ANNOTATION_FOLDER,
    VISUALIZATION_FOLDER
]:
    if not folder.is_dir():
        errors.append(f"Missing folder: {folder}")

if errors:
    for error in errors:
        print("ERROR:", error)
    raise SystemExit("Validation stopped.")

json_files = list(ANNOTATION_FOLDER.glob("frame_*.json"))
image_files = list(IMAGE_FOLDER.glob("frame_*.png"))
visualization_files = list(
    VISUALIZATION_FOLDER.glob("frame_*_skeleton.png")
)

print("\n========== FILE COUNTS ==========")
print("Images:", len(image_files))
print("Annotations:", len(json_files))
print("Visualizations:", len(visualization_files))

if len(image_files) != EXPECTED_FRAMES:
    errors.append(f"Expected 100 images, found {len(image_files)}")

if len(json_files) != EXPECTED_FRAMES:
    errors.append(f"Expected 100 annotations, found {len(json_files)}")

if len(visualization_files) != EXPECTED_FRAMES:
    errors.append(
        f"Expected 100 visualizations, found {len(visualization_files)}"
    )

for frame_number in range(1, EXPECTED_FRAMES + 1):

    filename = f"frame_{frame_number:04d}"

    image_path = IMAGE_FOLDER / f"{filename}.png"
    annotation_path = ANNOTATION_FOLDER / f"{filename}.json"
    visualization_path = (
        VISUALIZATION_FOLDER / f"{filename}_skeleton.png"
    )

    frame_errors = []

    for path in [image_path, annotation_path, visualization_path]:
        if not path.is_file():
            frame_errors.append(f"Missing file: {path.name}")

    if frame_errors:
        errors.extend(
            f"Frame {frame_number}: {message}"
            for message in frame_errors
        )
        continue

    try:
        with annotation_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("frame") != frame_number:
            frame_errors.append("Incorrect frame number")

        if data.get("action") != "jogging":
            frame_errors.append("Incorrect action")

        joints = data.get("joints")

        if not isinstance(joints, dict):
            frame_errors.append("joints is not a dictionary")
            joints = {}

        actual_names = set(joints.keys())

        if actual_names != EXPECTED_KEYPOINTS:
            frame_errors.append(
                f"Keypoint mismatch. Missing: "
                f"{sorted(EXPECTED_KEYPOINTS - actual_names)}, "
                f"Extra: {sorted(actual_names - EXPECTED_KEYPOINTS)}"
            )

        for name in EXPECTED_KEYPOINTS:

            if name not in joints:
                continue

            joint = joints[name]

            if not isinstance(joint, dict):
                frame_errors.append(f"{name}: Invalid joint structure")
                continue

            coords_2d = joint.get("2d")
            coords_3d = joint.get("3d")
            in_frame = joint.get("in_frame")

            if not isinstance(coords_2d, list) or len(coords_2d) != 2:
                frame_errors.append(f"{name}: Invalid 2D coordinates")
            else:
                valid_2d = all(
                    isinstance(v, (int, float))
                    and not isinstance(v, bool)
                    and math.isfinite(v)
                    for v in coords_2d
                )

                if not valid_2d:
                    frame_errors.append(f"{name}: Invalid 2D values")
                elif in_frame is True:
                    x, y = coords_2d
                    if not (0 <= x <= 1 and 0 <= y <= 1):
                        frame_errors.append(
                            f"{name}: In-frame coordinate outside [0,1]"
                        )

            if not isinstance(coords_3d, list) or len(coords_3d) != 3:
                frame_errors.append(f"{name}: Invalid 3D coordinates")
            else:
                valid_3d = all(
                    isinstance(v, (int, float))
                    and not isinstance(v, bool)
                    and math.isfinite(v)
                    for v in coords_3d
                )

                if not valid_3d:
                    frame_errors.append(f"{name}: Invalid 3D values")

            if not isinstance(in_frame, bool):
                frame_errors.append(f"{name}: Invalid in_frame flag")

    except (json.JSONDecodeError, OSError, TypeError, ValueError) as error:
        frame_errors.append(f"Could not validate annotation: {error}")

    if frame_errors:
        errors.extend(
            f"Frame {frame_number}: {message}"
            for message in frame_errors
        )
    else:
        valid_frames += 1

    if frame_number % 10 == 0:
        print(f"Validated {frame_number}/{EXPECTED_FRAMES}")

print("\n========== FINAL VALIDATION REPORT ==========")
print("Action: Jogging")
print("Expected frames:", EXPECTED_FRAMES)
print("Expected keypoints:", len(EXPECTED_KEYPOINTS))
print("Valid frames:", valid_frames)
print("Errors:", len(errors))

if errors:
    print("\n========== ERRORS ==========")
    for error in errors:
        print("ERROR:", error)
else:
    print("\nSUCCESS: All 100 Jogging frames passed validation.")

print("\n========== VALIDATION COMPLETED ==========")
