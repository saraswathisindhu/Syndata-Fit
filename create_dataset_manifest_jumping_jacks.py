
import csv
import json
from pathlib import Path

# ==========================================
# JUMPING JACKS DATASET MANIFEST
# ==========================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = DATASET / "jumping_jacks"

IMAGE_FOLDER = ACTION_FOLDER / "images"

ANNOTATION_FOLDER = (
    ACTION_FOLDER / "annotations_static_camera"
)

VISUALIZATION_FOLDER = (
    ACTION_FOLDER / "visualizations_static_camera"
)

OUTPUT_CSV = Path(
    r"C:\Users\sindu\OneDrive\Desktop\Syndata-Fit-Python\manifest_jumping_jacks.csv"
)

EXPECTED_FRAMES = 100

records = []
errors = []

# ==========================================
# PROCESS EACH FRAME
# ==========================================

print("\n========== CREATING JUMPING JACKS MANIFEST ==========")

for frame_number in range(1, EXPECTED_FRAMES + 1):

    filename = f"frame_{frame_number:04d}"

    image_path = IMAGE_FOLDER / f"{filename}.png"

    annotation_path = (
        ANNOTATION_FOLDER / f"{filename}.json"
    )

    visualization_path = (
        VISUALIZATION_FOLDER / f"{filename}.png"
    )

    # Check all files

    missing = []

    if not image_path.exists():
        missing.append("image")

    if not annotation_path.exists():
        missing.append("annotation")

    if not visualization_path.exists():
        missing.append("visualization")

    if missing:
        errors.append(
            f"{filename}: Missing {', '.join(missing)}"
        )
        continue

    # Read annotation

    try:
        with open(annotation_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        keypoint_count = len(data["keypoints"])

        if data.get("frame") != frame_number:
            errors.append(
                f"{filename}: Frame number mismatch"
            )
            continue

        if data.get("action") != "jumping_jacks":
            errors.append(
                f"{filename}: Action name mismatch"
            )
            continue

        record = {
            "frame": frame_number,
            "action": "jumping_jacks",
            "joint_count": keypoint_count,
            "image": image_path.relative_to(DATASET).as_posix(),
            "annotation": annotation_path.relative_to(DATASET).as_posix(),
            "visualization": visualization_path.relative_to(DATASET).as_posix()
        }

        records.append(record)

    except Exception as e:

        errors.append(
            f"{filename}: {str(e)}"
        )

    if frame_number % 10 == 0:
        print(f"Processed {frame_number}/{EXPECTED_FRAMES}")

# ==========================================
# WRITE CSV
# ==========================================

if records:

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as file:

        fieldnames = [
            "frame",
            "action",
            "joint_count",
            "image",
            "annotation",
            "visualization"
        ]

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

print("Action: Jumping Jacks")
print("Expected frames:", EXPECTED_FRAMES)
print("Manifest records:", len(records))
print("Errors:", len(errors))

if errors:

    for error in errors:
        print("ERROR:", error)

if len(records) == EXPECTED_FRAMES and not errors:

    print("\nSUCCESS: Jumping Jacks manifest created.")

    print("Output:", OUTPUT_CSV)

else:

    print("\nWARNING: Manifest is incomplete. Check errors.")
