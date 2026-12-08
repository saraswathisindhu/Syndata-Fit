
import json
import cv2
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# WALKING VISUALIZATION GENERATION
# FINAL 17-KEYPOINT VERSION
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

IMAGE_FOLDER = DATASET / "walking" / "images"

ANNOTATION_FOLDER = (
    DATASET / "walking" /
    "annotations_17keypoints_pelvis_triangle"
)

OUTPUT_FOLDER = (
    DATASET / "walking" /
    "visualizations_17keypoints_pelvis_triangle_generated"
)
EXPECTED_FRAMES = 100

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# SKELETON CONNECTIONS
# ==========================================

SKELETON_CONNECTIONS = [
    ("head", "neck"),

    ("neck", "left_shoulder"),
    ("neck", "right_shoulder"),

    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),

    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),

    ("left_shoulder", "left_hip"),
    ("right_shoulder", "right_hip"),

    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("left_ankle", "left_toe"),

    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
    ("right_ankle", "right_toe"),

    # Pelvis triangle
    ("left_hip", "pelvis"),
    ("pelvis", "right_hip"),
    ("left_hip", "right_hip")
]

# ==========================================
# DRAW SETTINGS
# ==========================================

LINE_COLOR = (0, 255, 0)
POINT_COLOR = (0, 0, 255)
TEXT_COLOR = (255, 255, 255)

LINE_THICKNESS = 2
POINT_RADIUS = 4

generated_count = 0
errors = []

# ==========================================
# CHECK INPUT FOLDERS
# ==========================================

if not IMAGE_FOLDER.exists():
    raise FileNotFoundError(IMAGE_FOLDER)

if not ANNOTATION_FOLDER.exists():
    raise FileNotFoundError(ANNOTATION_FOLDER)

annotation_files = sorted(
    ANNOTATION_FOLDER.glob("frame_*.json")
)

if len(annotation_files) != EXPECTED_FRAMES:
    raise RuntimeError(
        f"Expected {EXPECTED_FRAMES} annotations, "
        f"found {len(annotation_files)}"
    )

# ==========================================
# GENERATE VISUALIZATIONS
# ==========================================

for frame_number in range(1, EXPECTED_FRAMES + 1):

    filename = f"frame_{frame_number:04d}"

    image_path = IMAGE_FOLDER / f"{filename}.png"
    annotation_path = ANNOTATION_FOLDER / f"{filename}.json"
    output_path = OUTPUT_FOLDER / f"{filename}.png"

    try:

        if not image_path.exists():
            raise FileNotFoundError(image_path)

        if not annotation_path.exists():
            raise FileNotFoundError(annotation_path)

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Could not read image: {image_path}"
            )

        with open(
            annotation_path,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        if "keypoints" not in data:
            raise KeyError(
                "Missing top-level 'keypoints'"
            )

        keypoints = data["keypoints"]

        if len(keypoints) != 17:
            raise ValueError(
                f"Expected 17 keypoints, found {len(keypoints)}"
            )

        height, width = image.shape[:2]

        # ----------------------------------
        # DRAW SKELETON CONNECTIONS
        # ----------------------------------

        for point_a, point_b in SKELETON_CONNECTIONS:

            if point_a not in keypoints:
                continue

            if point_b not in keypoints:
                continue

            kp_a = keypoints[point_a]
            kp_b = keypoints[point_b]

            if not kp_a["in_frame"] or not kp_b["in_frame"]:
                continue

            x1 = int(kp_a["2d"][0] * width)
            y1 = int(kp_a["2d"][1] * height)

            x2 = int(kp_b["2d"][0] * width)
            y2 = int(kp_b["2d"][1] * height)

            cv2.line(
                image,
                (x1, y1),
                (x2, y2),
                LINE_COLOR,
                LINE_THICKNESS
            )

        # ----------------------------------
        # DRAW KEYPOINTS
        # ----------------------------------

        for point_name, point_data in keypoints.items():

            if not point_data["in_frame"]:
                continue

            x = int(point_data["2d"][0] * width)
            y = int(point_data["2d"][1] * height)

            cv2.circle(
                image,
                (x, y),
                POINT_RADIUS,
                POINT_COLOR,
                -1
            )

        # ----------------------------------
        # FRAME LABEL
        # ----------------------------------

        cv2.putText(
            image,
            f"Walking - Frame {frame_number}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            TEXT_COLOR,
            2,
            cv2.LINE_AA
        )

        # ----------------------------------
        # SAVE VISUALIZATION
        # ----------------------------------

        success = cv2.imwrite(
            str(output_path),
            image
        )

        if not success:
            raise RuntimeError(
                f"Could not save: {output_path}"
            )

        generated_count += 1

        print(
            f"Generated: {filename}.png"
        )

    except Exception as error:

        errors.append(
            f"{filename}: {error}"
        )

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== WALKING VISUALIZATION REPORT ==========")

print("Expected frames:", EXPECTED_FRAMES)
print("Generated visualizations:", generated_count)
print("Errors:", len(errors))

if errors:
    print("\nERROR DETAILS:")

    for error in errors:
        print(error)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\n========== PROCESS COMPLETED ==========")
