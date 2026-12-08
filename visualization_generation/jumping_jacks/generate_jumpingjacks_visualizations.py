
import json
import cv2
from pathlib import Path

# ==========================================
# PATHS - JUMPING JACKS STATIC CAMERA ONLY
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jumping_jacks"

IMAGE_FOLDER = ACTION_FOLDER / "images"

ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_static_camera"
)

OUTPUT_FOLDER = (
    ACTION_FOLDER / "visualizations_static_camera_generated"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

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
    ("right_ankle", "right_toe")
]

# ==========================================
# VALIDATE INPUT FOLDERS
# ==========================================

if not IMAGE_FOLDER.exists():
    raise FileNotFoundError(
        f"Image folder not found: {IMAGE_FOLDER}"
    )

if not ANNOTATION_FOLDER.exists():
    raise FileNotFoundError(
        f"Annotation folder not found: {ANNOTATION_FOLDER}"
    )

files = sorted(ANNOTATION_FOLDER.glob("frame_*.json"))

print("Jumping Jacks annotation files:", len(files))

if len(files) != 100:
    raise RuntimeError(
        f"Expected 100 JSON files, found {len(files)}"
    )

# ==========================================
# GENERATE VISUALIZATIONS
# ==========================================

generated = 0
errors = 0

for annotation_file in files:

    frame_number = int(
        annotation_file.stem.split("_")[1]
    )

    image_file = (
        IMAGE_FOLDER /
        f"frame_{frame_number:04d}.png"
    )

    if not image_file.exists():
        print("Missing image:", image_file.name)
        errors += 1
        continue

    with open(annotation_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    image = cv2.imread(str(image_file))

    if image is None:
        print("Could not read:", image_file.name)
        errors += 1
        continue

    height, width = image.shape[:2]

    keypoints = data["keypoints"]

    # Draw skeleton connections
    for joint_a, joint_b in CONNECTIONS:

        if joint_a not in keypoints or joint_b not in keypoints:
            continue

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
    for joint_name, joint in keypoints.items():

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

    # Add frame label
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

    if not cv2.imwrite(str(output_file), image):
        print("Could not save:", output_file.name)
        errors += 1
        continue

    generated += 1
    print("Generated:", output_file.name)

# ==========================================
# FINAL REPORT
# ==========================================

print("\nJUMPING JACKS VISUALIZATION COMPLETED")
print("Generated:", generated)
print("Errors:", errors)
print("Saved to:", OUTPUT_FOLDER)
