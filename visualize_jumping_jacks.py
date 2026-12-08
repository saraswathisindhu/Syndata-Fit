
import json
import math
import cv2
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JUMPING JACKS VISUALIZATION GENERATOR
# 17 KEYPOINTS - STATIC CAMERA
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION = "jumping_jacks"
EXPECTED_FRAMES = 100
EXPECTED_KEYPOINT_COUNT = 17

ACTION_FOLDER = DATASET / ACTION
IMAGE_FOLDER = ACTION_FOLDER / "images"
ANNOTATION_FOLDER = ACTION_FOLDER / "annotations_static_camera"
OUTPUT_FOLDER = ACTION_FOLDER / "visualizations_static_camera"

# ==========================================
# EXPECTED KEYPOINTS
# ==========================================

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
    "right_toe",
}

# ==========================================
# SKELETON CONNECTIONS
# ==========================================

CONNECTIONS = [
    ("nose", "neck"),
    ("neck", "left_shoulder"),
    ("neck", "right_shoulder"),
    ("left_shoulder", "right_shoulder"),
    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),
    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),
    ("neck", "pelvis"),
    ("pelvis", "left_hip"),
    ("pelvis", "right_hip"),
    ("left_hip", "right_hip"),
    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("left_ankle", "left_toe"),
    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
    ("right_ankle", "right_toe"),
]

# ==========================================
# VALIDATION HELPERS
# ==========================================

def is_valid_vector(value, expected_length):
    if not isinstance(value, list):
        return False

    if len(value) != expected_length:
        return False

    return all(
        isinstance(number, (int, float))
        and not isinstance(number, bool)
        and math.isfinite(number)
        for number in value
    )


def validate_annotation(data, expected_frame):
    if not isinstance(data, dict):
        return False, "JSON root must be an object"

    if data.get("action") != ACTION:
        return False, "Incorrect action name"

    if data.get("frame") != expected_frame:
        return False, "Frame number mismatch"

    keypoints = data.get("keypoints")

    if not isinstance(keypoints, dict):
        return False, "Missing or invalid keypoints object"

    actual_names = set(keypoints.keys())

    if actual_names != EXPECTED_KEYPOINTS:
        missing = EXPECTED_KEYPOINTS - actual_names
        unexpected = actual_names - EXPECTED_KEYPOINTS

        return False, (
            f"Keypoint mismatch; missing={sorted(missing)}, "
            f"unexpected={sorted(unexpected)}"
        )

    if len(keypoints) != EXPECTED_KEYPOINT_COUNT:
        return False, "Incorrect keypoint count"

    for name, joint in keypoints.items():

        if not isinstance(joint, dict):
            return False, f"{name}: invalid joint object"

        if not is_valid_vector(joint.get("2d"), 2):
            return False, f"{name}: invalid 2D coordinates"

        if not is_valid_vector(joint.get("3d"), 3):
            return False, f"{name}: invalid 3D coordinates"

        if not isinstance(joint.get("in_frame"), bool):
            return False, f"{name}: in_frame must be Boolean"

        if joint["in_frame"]:
            x, y = joint["2d"]

            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                return False, f"{name}: visible 2D coordinates out of bounds"

    return True, "Valid"


# ==========================================
# INPUT CHECKS
# ==========================================

for folder in (
    IMAGE_FOLDER,
    ANNOTATION_FOLDER,
):
    if not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

files = sorted(ANNOTATION_FOLDER.glob("frame_*.json"))

print("Jumping Jacks annotation files:", len(files))

if len(files) != EXPECTED_FRAMES:
    raise RuntimeError(
        f"Expected {EXPECTED_FRAMES} JSON files, found {len(files)}"
    )

expected_names = {
    f"frame_{number:04d}.json"
    for number in range(1, EXPECTED_FRAMES + 1)
}

actual_names = {file.name for file in files}

if actual_names != expected_names:
    raise RuntimeError(
        "Annotation filenames are missing, duplicated, or unexpected"
    )

# ==========================================
# VALIDATION AND VISUALIZATION
# ==========================================

generated = 0
errors = 0

for annotation_file in files:

    try:
        frame_number = int(
            annotation_file.stem.split("_")[1]
        )

        image_file = IMAGE_FOLDER / (
            f"frame_{frame_number:04d}.png"
        )

        if not image_file.is_file():
            raise FileNotFoundError(
                f"Missing image: {image_file.name}"
            )

        with open(annotation_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        valid, message = validate_annotation(
            data,
            frame_number
        )

        if not valid:
            raise ValueError(message)

        image = cv2.imread(str(image_file))

        if image is None:
            raise ValueError(
                f"Could not read image: {image_file.name}"
            )

        height, width = image.shape[:2]
        keypoints = data["keypoints"]

        # Draw skeleton connections
        for joint_a, joint_b in CONNECTIONS:

            a = keypoints[joint_a]
            b = keypoints[joint_b]

            if not a["in_frame"] or not b["in_frame"]:
                continue

            x1 = int(a["2d"][0] * width)
            y1 = int(a["2d"][1] * height)

            x2 = int(b["2d"][0] * width)
            y2 = int(b["2d"][1] * height)

            cv2.line(
                image,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

        # Draw keypoints
        for joint in keypoints.values():

            if not joint["in_frame"]:
                continue

            x = int(joint["2d"][0] * width)
            y = int(joint["2d"][1] * height)

            cv2.circle(
                image,
                (x, y),
                4,
                (0, 0, 255),
                -1
            )

        # Frame label
        cv2.putText(
            image,
            f"Jumping Jacks - Frame {frame_number}",
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        output_file = (
            OUTPUT_FOLDER /
            f"frame_{frame_number:04d}.png"
        )

        # Do not write images during the review stage.
        # Generation will be enabled only after approval.

        generated += 1
        print("Validated:", annotation_file.name)

    except Exception as error:
        errors += 1
        print(
            f"ERROR - {annotation_file.name}: {error}"
        )

# ==========================================
# FINAL REPORT
# ==========================================

print("\nJUMPING JACKS VISUALIZATION REVIEW")
print("Validated frames:", generated)
print("Errors:", errors)
print("Expected frames:", EXPECTED_FRAMES)
print("Output folder:", OUTPUT_FOLDER)
print("Image generation: DISABLED")
