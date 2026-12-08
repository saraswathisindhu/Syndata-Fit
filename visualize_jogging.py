
import json
import math
import cv2
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JOGGING DATASET
# V2 ANNOTATION VISUALIZATION
# VISUALIZATION ONLY - NO ANNOTATION CHANGES
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jogging"

IMAGE_FOLDER = ACTION_FOLDER / "images"

ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_camera_test_v2"
)

VISUALIZATION_FOLDER = (
    ACTION_FOLDER / "visualizations_camera_test_v2"
)

EXPECTED_FRAMES = 100

EXPECTED_KEYPOINTS = [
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
    "hips"
]

EXPECTED_KEYPOINT_SET = set(EXPECTED_KEYPOINTS)

# Same 19 connections as the original visualizer.
CONNECTIONS = [
    ("head", "neck"),
    ("neck", "left_shoulder"),
    ("neck", "right_shoulder"),
    ("left_shoulder", "right_shoulder"),
    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),
    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),
    ("left_shoulder", "hips"),
    ("right_shoulder", "hips"),
    ("hips", "left_hip"),
    ("hips", "right_hip"),
    ("left_hip", "right_hip"),
    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("left_ankle", "left_toe"),
    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
    ("right_ankle", "right_toe")
]

# ==========================================
# VALIDATION
# ==========================================

def validate_joint(name, joint):

    if not isinstance(joint, dict):
        raise ValueError(f"{name}: invalid joint structure")

    coordinates = joint.get("2d")

    if not isinstance(coordinates, list) or len(coordinates) != 2:
        raise ValueError(f"{name}: invalid 2D coordinates")

    for value in coordinates:

        if isinstance(value, bool):
            raise ValueError(f"{name}: Boolean coordinate")

        if not isinstance(value, (int, float)):
            raise ValueError(f"{name}: non-numeric coordinate")

        if not math.isfinite(value):
            raise ValueError(f"{name}: non-finite coordinate")

    if not isinstance(joint.get("in_frame"), bool):
        raise ValueError(f"{name}: invalid in_frame flag")


# ==========================================
# CHECK FOLDERS
# ==========================================

for folder in [IMAGE_FOLDER, ANNOTATION_FOLDER]:

    if not folder.is_dir():
        raise FileNotFoundError(
            f"Required folder not found: {folder}"
        )

# Never overwrite an existing visualization folder.
if VISUALIZATION_FOLDER.exists():

    if any(VISUALIZATION_FOLDER.iterdir()):
        raise RuntimeError(
            f"Output folder is not empty: {VISUALIZATION_FOLDER}"
        )

else:
    VISUALIZATION_FOLDER.mkdir(parents=True)

# ==========================================
# CHECK FRAME SEQUENCE
# ==========================================

print("\n========== JOGGING V2 VISUALIZATION ==========")

print("Image folder:", IMAGE_FOLDER)
print("Annotation folder:", ANNOTATION_FOLDER)
print("Output folder:", VISUALIZATION_FOLDER)

generated = 0
errors = 0

# ==========================================
# PROCESS FRAMES
# ==========================================

for frame_number in range(1, EXPECTED_FRAMES + 1):

    image_path = IMAGE_FOLDER / f"frame_{frame_number:04d}.png"

    json_path = (
        ANNOTATION_FOLDER /
        f"frame_{frame_number:04d}.json"
    )

    output_path = (
        VISUALIZATION_FOLDER /
        f"frame_{frame_number:04d}.png"
    )

    try:

        if not image_path.is_file():
            raise FileNotFoundError(image_path.name)

        if not json_path.is_file():
            raise FileNotFoundError(json_path.name)

        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("action") != "jogging":
            raise ValueError("Incorrect action")

        if data.get("frame") != frame_number:
            raise ValueError("Frame number mismatch")

        joints = data.get("joints")

        if not isinstance(joints, dict):
            raise ValueError("Missing top-level joints dictionary")

        if set(joints.keys()) != EXPECTED_KEYPOINT_SET:
            raise ValueError("Keypoint names do not match expected set")

        for name in EXPECTED_KEYPOINTS:
            validate_joint(name, joints[name])

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError("Could not read image")

        height, width = image.shape[:2]

        pixel_points = {}

        for name in EXPECTED_KEYPOINTS:

            joint = joints[name]

            if not joint["in_frame"]:
                continue

            x, y = joint["2d"]

            if not (0 <= x <= 1 and 0 <= y <= 1):
                raise ValueError(
                    f"{name}: visible point outside normalized frame"
                )

            pixel_x = int(round(x * (width - 1)))
            pixel_y = int(round(y * (height - 1)))

            pixel_points[name] = (pixel_x, pixel_y)

        # Draw skeleton connections.
        for start_name, end_name in CONNECTIONS:

            if (
                start_name in pixel_points
                and end_name in pixel_points
            ):

                cv2.line(
                    image,
                    pixel_points[start_name],
                    pixel_points[end_name],
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

        # Draw keypoints.
        for name, point in pixel_points.items():

            cv2.circle(
                image,
                point,
                5,
                (0, 0, 255),
                -1,
                cv2.LINE_AA
            )

        cv2.putText(
            image,
            f"Jogging V2 - Frame {frame_number}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )

        if not cv2.imwrite(str(output_path), image):
            raise RuntimeError("Could not save visualization")

        generated += 1

        if generated % 10 == 0:
            print(f"Visualized {generated}/{EXPECTED_FRAMES}")

    except Exception as error:

        errors += 1
        print(f"ERROR frame {frame_number}: {error}")

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== FINAL REPORT ==========")

print("Expected frames:", EXPECTED_FRAMES)
print("Visualizations generated:", generated)
print("Errors:", errors)
print("Output folder:", VISUALIZATION_FOLDER)

print("Source images modified: NO")
print("Source annotations modified: NO")

if generated == EXPECTED_FRAMES and errors == 0:
    print("\nSUCCESS: All 100 V2 visualizations generated.")
else:
    print("\nWARNING: Review the reported errors.")
