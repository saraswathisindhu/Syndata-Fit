
import json
import cv2
from pathlib import Path

# ==========================================
# JOGGING DATASET PATHS
# CAMERA CORRECTION VISUALIZATION TEST
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jogging"

IMAGE_FOLDER = ACTION_FOLDER / "images"

# Read new camera-based annotations
ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_camera_test"
)

# Separate output folder
OUTPUT_FOLDER = (
    DATASET / "jogging" / "annotations_camera_test_generated"
)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# EXPECTED 17 KEYPOINTS
# ==========================================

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

# ==========================================
# SKELETON CONNECTIONS
# ==========================================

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
# CHECK DATASET FOLDERS
# ==========================================

if not IMAGE_FOLDER.exists():
    raise FileNotFoundError(
        f"Image folder not found: {IMAGE_FOLDER}"
    )

if not ANNOTATION_FOLDER.exists():
    raise FileNotFoundError(
        f"Annotation folder not found: {ANNOTATION_FOLDER}"
    )

json_files = sorted(
    ANNOTATION_FOLDER.glob("frame_*.json")
)

print("\n========== JOGGING CAMERA VISUALIZATION TEST ==========")
print("Annotations found:", len(json_files))
print("Image folder:", IMAGE_FOLDER)
print("Annotation folder:", ANNOTATION_FOLDER)
print("Output folder:", OUTPUT_FOLDER)

if len(json_files) != 100:
    raise ValueError(
        f"Expected 100 annotation files, found {len(json_files)}"
    )

# ==========================================
# PROCESS EACH FRAME
# ==========================================

generated = 0
errors = 0

for json_file in json_files:

    try:
        # Read camera-based annotation
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        frame_number = int(data["frame"])

        if data.get("action") != "jogging":
            raise ValueError(
                f"Unexpected action: {data.get('action')}"
            )

        joints = data["joints"]

        # Check all expected keypoints
        missing = [
            name for name in EXPECTED_KEYPOINTS
            if name not in joints
        ]

        if missing:
            raise ValueError(
                f"Missing keypoints: {missing}"
            )

        # Corresponding image
        image_path = (
            IMAGE_FOLDER /
            f"frame_{frame_number:04d}.png"
        )

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image missing: {image_path}"
            )

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Could not read image: {image_path}"
            )

        height, width = image.shape[:2]

        # ==================================
        # CONVERT NORMALIZED 2D COORDINATES
        # ==================================

        points = {}

        for name in EXPECTED_KEYPOINTS:

            joint = joints[name]

            if not joint.get("in_frame", False):
                points[name] = None
                continue

            x_norm, y_norm = joint["2d"]

            x = int(x_norm * width)
            y = int(y_norm * height)

            points[name] = (x, y)

        # ==================================
        # DRAW SKELETON CONNECTIONS
        # ==================================

        for joint_a, joint_b in CONNECTIONS:

            point_a = points[joint_a]
            point_b = points[joint_b]

            if point_a is not None and point_b is not None:

                cv2.line(
                    image,
                    point_a,
                    point_b,
                    (0, 255, 0),
                    3
                )

        # ==================================
        # DRAW KEYPOINTS
        # ==================================

        for name, point in points.items():

            if point is not None:

                cv2.circle(
                    image,
                    point,
                    6,
                    (0, 0, 255),
                    -1
                )

        # ==================================
        # FRAME LABEL
        # ==================================

        cv2.putText(
            image,
            f"Jogging - Camera Test - Frame {frame_number}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # ==================================
        # SAVE VISUALIZATION
        # ==================================

        output_path = (
            OUTPUT_FOLDER /
            f"frame_{frame_number:04d}_skeleton.png"
        )

        success = cv2.imwrite(
            str(output_path),
            image
        )

        if not success:
            raise IOError(
                f"Could not save: {output_path}"
            )

        generated += 1

        if generated % 10 == 0:
            print(f"Generated {generated}/100")

    except Exception as e:

        errors += 1
        print(f"ERROR in {json_file.name}: {e}")

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== FINAL REPORT ==========")
print("Action: Jogging")
print("Version: Camera Correction Test")
print("Expected frames: 100")
print("Generated visualizations:", generated)
print("Errors:", errors)
print("Output folder:", OUTPUT_FOLDER)

if generated == 100 and errors == 0:
    print("\nSUCCESS: All 100 camera test visualizations generated.")
else:
    print("\nWARNING: Check the errors before comparing results.")
