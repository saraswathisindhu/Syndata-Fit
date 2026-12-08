
import json
import csv
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# WALKING DATASET MANIFEST
# FINAL 17-KEYPOINT VERSION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent

DATASET_ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION = "walking"
EXPECTED_FRAMES = 100

ANNOTATION_DIR = (
    DATASET_ROOT / ACTION / "annotations_17keypoints_pelvis_triangle"
)

IMAGE_DIR = DATASET_ROOT / ACTION / "images"

VISUALIZATION_DIR = (
    DATASET_ROOT / ACTION / "visualizations_17keypoints_pelvis_triangle"
)

OUTPUT_FILE = PROJECT_ROOT / "manifest_walking.csv"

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
    "pelvis",
}


def main():
    records = []
    errors = []

    for folder in (ANNOTATION_DIR, IMAGE_DIR, VISUALIZATION_DIR):
        if not folder.is_dir():
            errors.append(f"Missing folder: {folder}")

    if errors:
        for error in errors:
            print("ERROR:", error)
        return

    for frame_number in range(1, EXPECTED_FRAMES + 1):
        filename = f"frame_{frame_number:04d}"

        annotation_path = ANNOTATION_DIR / f"{filename}.json"
        image_path = IMAGE_DIR / f"{filename}.png"
        visualization_path = VISUALIZATION_DIR / f"{filename}.png"

        missing = [
            str(path)
            for path in (annotation_path, image_path, visualization_path)
            if not path.is_file()
        ]

        if missing:
            errors.append(f"{filename}: missing files: {missing}")
            continue

        try:
            with annotation_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if data.get("frame") != frame_number:
                errors.append(
                    f"{filename}: incorrect frame value "
                    f"{data.get('frame')}"
                )
                continue

            if data.get("action") != ACTION:
                errors.append(
                    f"{filename}: incorrect action "
                    f"{data.get('action')}"
                )
                continue

            keypoints = data.get("keypoints")

            if not isinstance(keypoints, dict):
                errors.append(f"{filename}: missing keypoints object")
                continue

            actual_names = set(keypoints.keys())

            if actual_names != EXPECTED_KEYPOINTS:
                errors.append(
                    f"{filename}: keypoint schema mismatch. "
                    f"Missing={sorted(EXPECTED_KEYPOINTS - actual_names)}, "
                    f"Extra={sorted(actual_names - EXPECTED_KEYPOINTS)}"
                )
                continue

            records.append({
                "frame": frame_number,
                "action": ACTION,
                "joint_count": len(keypoints),
                "image": str(image_path.relative_to(DATASET_ROOT)),
                "annotation": str(annotation_path.relative_to(DATASET_ROOT)),
                "visualization": str(
                    visualization_path.relative_to(DATASET_ROOT)
                ),
            })

        except (json.JSONDecodeError, OSError, ValueError) as error:
            errors.append(f"{filename}: {error}")

    if errors:
        print("\nMANIFEST NOT CREATED — VALIDATION ERRORS:")
        for error in errors:
            print("ERROR:", error)
        print(f"\nValid frames: {len(records)}/{EXPECTED_FRAMES}")
        return

    if len(records) != EXPECTED_FRAMES:
        print(
            f"MANIFEST NOT CREATED — expected {EXPECTED_FRAMES} "
            f"records, found {len(records)}"
        )
        return

    fieldnames = [
        "frame",
        "action",
        "joint_count",
        "image",
        "annotation",
        "visualization",
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print("\nWALKING MANIFEST CREATED SUCCESSFULLY")
    print("Frames:", len(records))
    print("Keypoints per frame: 17")
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
