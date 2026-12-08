
import csv
import json
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JOGGING CAMERA-TEST DATASET MANIFEST
# ==========================================

DATASET_ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION = "jogging"

ACTION_FOLDER = DATASET_ROOT / ACTION

IMAGE_FOLDER = ACTION_FOLDER / "images"

ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_camera_test"
)

VISUALIZATION_FOLDER = (
    ACTION_FOLDER / "visualizations_camera_test"
)

# Save manifest separately in the Python project
PROJECT_FOLDER = Path(__file__).resolve().parent

MANIFEST_PATH = (
    PROJECT_FOLDER / "manifest_jogging_camera_test.csv"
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

# ==========================================
# CHECK FOLDERS
# ==========================================

for folder in [
    IMAGE_FOLDER,
    ANNOTATION_FOLDER,
    VISUALIZATION_FOLDER
]:

    if not folder.is_dir():
        raise FileNotFoundError(
            f"Folder not found: {folder}"
        )

print("\n========== JOGGING MANIFEST GENERATOR ==========")

print("Dataset:", DATASET_ROOT)
print("Images:", IMAGE_FOLDER)
print("Annotations:", ANNOTATION_FOLDER)
print("Visualizations:", VISUALIZATION_FOLDER)

# ==========================================
# FIND ANNOTATION FILES
# ==========================================

json_files = sorted(
    ANNOTATION_FOLDER.glob("frame_*.json")
)

if len(json_files) != EXPECTED_FRAMES:
    raise ValueError(
        f"Expected {EXPECTED_FRAMES} annotations, "
        f"found {len(json_files)}"
    )

records = []
errors = []

# ==========================================
# CREATE MANIFEST RECORDS
# ==========================================

for json_file in json_files:

    try:

        frame_number = int(
            json_file.stem.replace("frame_", "")
        )

        image_path = (
            IMAGE_FOLDER /
            f"frame_{frame_number:04d}.png"
        )

        visualization_path = (
            VISUALIZATION_FOLDER /
            f"frame_{frame_number:04d}_skeleton.png"
        )

        # Check matching files
        if not image_path.is_file():
            raise FileNotFoundError(
                f"Missing image: {image_path.name}"
            )

        if not visualization_path.is_file():
            raise FileNotFoundError(
                f"Missing visualization: "
                f"{visualization_path.name}"
            )

        # Read annotation
        with open(
            json_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        # Validate frame and action
        if data.get("frame") != frame_number:
            raise ValueError(
                "Incorrect frame number in JSON"
            )

        if data.get("action") != ACTION:
            raise ValueError(
                "Incorrect action label in JSON"
            )

        joints = data.get("joints")

        if not isinstance(joints, dict):
            raise ValueError(
                "Invalid joints structure"
            )

        if set(joints.keys()) != set(EXPECTED_KEYPOINTS):
            raise ValueError(
                "Incorrect keypoint names"
            )

        # Relative paths make the manifest portable
        image_relative = image_path.relative_to(
            DATASET_ROOT
        )

        annotation_relative = json_file.relative_to(
            DATASET_ROOT
        )

        visualization_relative = (
            visualization_path.relative_to(
                DATASET_ROOT
            )
        )

        records.append({
            "frame": frame_number,
            "action": ACTION,
            "joint_count": len(joints),
            "image": image_relative.as_posix(),
            "annotation": annotation_relative.as_posix(),
            "visualization": visualization_relative.as_posix()
        })

    except Exception as error:

        errors.append(
            f"{json_file.name}: {error}"
        )

# ==========================================
# STOP IF ERRORS EXIST
# ==========================================

if errors:

    print("\nMANIFEST GENERATION FAILED")

    for error in errors:
        print("-", error)

    raise SystemExit(
        "Fix the reported issues before generating the manifest."
    )

# ==========================================
# CHECK FRAME COUNT
# ==========================================

if len(records) != EXPECTED_FRAMES:
    raise ValueError(
        f"Expected {EXPECTED_FRAMES} records, "
        f"created {len(records)}"
    )

# ==========================================
# WRITE CSV MANIFEST
# ==========================================

fieldnames = [
    "frame",
    "action",
    "joint_count",
    "image",
    "annotation",
    "visualization"
]

with open(
    MANIFEST_PATH,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(records)

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== MANIFEST REPORT ==========")

print("Action:", ACTION)
print("Expected frames:", EXPECTED_FRAMES)
print("Manifest records:", len(records))
print("Keypoints per frame:", len(EXPECTED_KEYPOINTS))
print("Errors:", len(errors))

print("\nManifest saved:")
print(MANIFEST_PATH)

print("\nSUCCESS: Jogging camera-test manifest created.")
