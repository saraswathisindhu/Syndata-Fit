
import json
import math
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# WALKING DATASET VALIDATION
# FINAL 17-KEYPOINT VERSION
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "walking"

IMAGE_FOLDER = ACTION_FOLDER / "images"

ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_17keypoints_pelvis_triangle"
)

VISUALIZATION_FOLDER = (
    ACTION_FOLDER / "visualizations_17keypoints_pelvis_triangle"
)

EXPECTED_FRAMES = 100
EXPECTED_ACTION = "walking"

EXPECTED_KEYPOINTS = {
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
    "pelvis"
}

errors = []
valid_frames = 0

print("\n========== WALKING DATASET VALIDATION ==========")

print("\nDataset folders:")
print("Images:", IMAGE_FOLDER)
print("Annotations:", ANNOTATION_FOLDER)
print("Visualizations:", VISUALIZATION_FOLDER)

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

images = list(IMAGE_FOLDER.glob("*.png"))
annotations = list(ANNOTATION_FOLDER.glob("*.json"))
visualizations = list(VISUALIZATION_FOLDER.glob("*.png"))

print("\n========== FILE COUNTS ==========")
print("Images:", len(images))
print("Annotations:", len(annotations))
print("Visualizations:", len(visualizations))

if len(images) != EXPECTED_FRAMES:
    errors.append(
        f"Expected {EXPECTED_FRAMES} images, found {len(images)}"
    )

if len(annotations) != EXPECTED_FRAMES:
    errors.append(
        f"Expected {EXPECTED_FRAMES} annotations, found {len(annotations)}"
    )

if len(visualizations) != EXPECTED_FRAMES:
    errors.append(
        f"Expected {EXPECTED_FRAMES} visualizations, found {len(visualizations)}"
    )

for frame_number in range(1, EXPECTED_FRAMES + 1):

    filename = f"frame_{frame_number:04d}"

    image_path = IMAGE_FOLDER / f"{filename}.png"
    annotation_path = ANNOTATION_FOLDER / f"{filename}.json"
    visualization_path = VISUALIZATION_FOLDER / f"{filename}.png"

    frame_errors = []

    if not image_path.is_file():
        frame_errors.append("Image missing")

    if not annotation_path.is_file():
        frame_errors.append("Annotation missing")

    if not visualization_path.is_file():
        frame_errors.append("Visualization missing")

    if frame_errors:
        errors.extend(
            f"Frame {frame_number}: {message}"
            for message in frame_errors
        )
        continue

    try:
        with annotation_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        errors.append(
            f"Frame {frame_number}: Invalid JSON - {error}"
        )
        continue

    if data.get("frame") != frame_number:
        frame_errors.append("Incorrect frame number")

    if data.get("action") != EXPECTED_ACTION:
        frame_errors.append("Incorrect action name")

    keypoints = data.get("keypoints")

    if not isinstance(keypoints, dict):
        frame_errors.append("Keypoints is not a dictionary")
        keypoints = {}

    actual_names = set(keypoints.keys())

    missing_names = EXPECTED_KEYPOINTS - actual_names
    extra_names = actual_names - EXPECTED_KEYPOINTS

    if missing_names:
        frame_errors.append(
            f"Missing keypoints: {sorted(missing_names)}"
        )

    if extra_names:
        frame_errors.append(
            f"Unexpected keypoints: {sorted(extra_names)}"
        )

    for joint_name in EXPECTED_KEYPOINTS:

        if joint_name not in keypoints:
            continue

        joint = keypoints[joint_name]

        if not isinstance(joint, dict):
            frame_errors.append(
                f"{joint_name}: Invalid joint structure"
            )
            continue

        coordinates_2d = joint.get("2d")
        coordinates_3d = joint.get("3d")
        in_frame = joint.get("in_frame")

        if (
            not isinstance(coordinates_2d, list)
            or len(coordinates_2d) != 2
        ):
            frame_errors.append(
                f"{joint_name}: Invalid 2D coordinates"
            )
        else:
            valid_2d = all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in coordinates_2d
            )

            if not valid_2d:
                frame_errors.append(
                    f"{joint_name}: Invalid numeric 2D values"
                )
            elif in_frame is True:
                x, y = coordinates_2d

                if not (0 <= x <= 1 and 0 <= y <= 1):
                    frame_errors.append(
                        f"{joint_name}: In-frame coordinate outside [0,1]"
                    )

        if (
            not isinstance(coordinates_3d, list)
            or len(coordinates_3d) != 3
        ):
            frame_errors.append(
                f"{joint_name}: Invalid 3D coordinates"
            )
        else:
            valid_3d = all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in coordinates_3d
            )

            if not valid_3d:
                frame_errors.append(
                    f"{joint_name}: Invalid numeric 3D values"
                )

        if not isinstance(in_frame, bool):
            frame_errors.append(
                f"{joint_name}: Invalid in_frame flag"
            )

    if frame_errors:
        for message in frame_errors:
            errors.append(
                f"Frame {frame_number}: {message}"
            )
    else:
        valid_frames += 1

    if frame_number % 10 == 0:
        print(
            f"Validated {frame_number}/{EXPECTED_FRAMES}"
        )

print("\n========== FINAL VALIDATION REPORT ==========")
print("Action: Walking")
print("Expected frames:", EXPECTED_FRAMES)
print("Expected keypoints per frame:", len(EXPECTED_KEYPOINTS))
print("Valid frames:", valid_frames)
print("Errors:", len(errors))

if errors:
    print("\n========== ERRORS ==========")
    for error in errors:
        print("ERROR:", error)
else:
    print("\nSUCCESS: All 100 Walking frames passed validation.")

print("\n========== VALIDATION COMPLETED ==========")
