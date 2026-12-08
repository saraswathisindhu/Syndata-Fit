
import json
import math
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JUMPING JACKS DATASET VALIDATION
# FINAL 17-KEYPOINT VERSION
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jumping_jacks"
IMAGE_FOLDER = ACTION_FOLDER / "images"
ANNOTATION_FOLDER = ACTION_FOLDER / "annotations_static_camera"
VISUALIZATION_FOLDER = ACTION_FOLDER / "visualizations_static_camera"

EXPECTED_FRAMES = 100
EXPECTED_ACTION = "jumping_jacks"

EXPECTED_KEYPOINTS = {
    "nose",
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
    "pelvis",
    "left_toe",
    "right_toe"
}

errors = []
valid_frames = 0

print("\n========== JUMPING JACKS DATASET VALIDATION ==========")

print("\nDataset folders:")
print("Images:", IMAGE_FOLDER)
print("Annotations:", ANNOTATION_FOLDER)
print("Visualizations:", VISUALIZATION_FOLDER)

# ==========================================
# CHECK FOLDERS
# ==========================================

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

# ==========================================
# FILE COUNTS
# ==========================================

images = list(IMAGE_FOLDER.glob("frame_*.png"))
annotations = list(ANNOTATION_FOLDER.glob("frame_*.json"))
visualizations = list(VISUALIZATION_FOLDER.glob("frame_*.png"))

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

# ==========================================
# VALIDATE EACH FRAME
# ==========================================

for frame_number in range(1, EXPECTED_FRAMES + 1):

    filename = f"frame_{frame_number:04d}"

    image_path = IMAGE_FOLDER / f"{filename}.png"
    annotation_path = ANNOTATION_FOLDER / f"{filename}.json"
    visualization_path = VISUALIZATION_FOLDER / f"{filename}.png"

    frame_errors = []

    # Check file existence
    for path in [
        image_path,
        annotation_path,
        visualization_path
    ]:
        if not path.is_file():
            frame_errors.append(f"Missing file: {path.name}")

    if frame_errors:
        errors.extend(
            f"Frame {frame_number}: {message}"
            for message in frame_errors
        )
        continue

    # Read JSON
    try:
        with annotation_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        errors.append(
            f"Frame {frame_number}: Invalid JSON - {error}"
        )
        continue

    # Check frame and action
    if data.get("frame") != frame_number:
        frame_errors.append("Incorrect frame number")

    if data.get("action") != EXPECTED_ACTION:
        frame_errors.append("Incorrect action name")

    # Check keypoints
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

    # Validate every joint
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

        # 2D coordinates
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

        # 3D coordinates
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

        # Visibility flag
        if not isinstance(in_frame, bool):
            frame_errors.append(
                f"{joint_name}: Invalid in_frame flag"
            )

    # Frame result
    if frame_errors:
        errors.extend(
            f"Frame {frame_number}: {message}"
            for message in frame_errors
        )
    else:
        valid_frames += 1

    if frame_number % 10 == 0:
        print(
            f"Validated {frame_number}/{EXPECTED_FRAMES}"
        )

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== FINAL VALIDATION REPORT ==========")
print("Action:", EXPECTED_ACTION)
print("Expected frames:", EXPECTED_FRAMES)
print("Expected keypoints per frame:", len(EXPECTED_KEYPOINTS))
print("Valid frames:", valid_frames)
print("Errors:", len(errors))

if errors:
    print("\n========== ERRORS ==========")
    for error in errors:
        print("ERROR:", error)
else:
    print(
        "\nSUCCESS: All 100 Jumping Jacks frames passed validation."
    )

print("\n========== VALIDATION COMPLETED ==========")
