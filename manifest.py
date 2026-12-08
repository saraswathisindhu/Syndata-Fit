
import csv
import json
from pathlib import Path
import os

# ==========================================
# SYNDATA-FIT
# PORTABLE MASTER MANIFEST GENERATOR
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_CANDIDATES = [
    BASE_DIR / "Syndata_Output",
    BASE_DIR.parent / "Syndata_Output",
    BASE_DIR.parent / "New folder" / "Syndata_Output"
]

# Action-specific dataset configuration
ACTION_CONFIG = {
    "walking": {
        "annotation_folder": "annotations_17keypoints_pelvis_triangle",
        "visualization_folder": "visualizations_17keypoints_pelvis_triangle",
        "json_key": "keypoints",
        "visualization_suffix": ""
    },
    "jogging": {
        "annotation_folder": "annotations_camera_test",
        "visualization_folder": "visualizations_camera_test",
        "json_key": "joints",
        "visualization_suffix": "_skeleton"
    },
    "jumping_jacks": {
        "annotation_folder": "annotations_static_camera",
        "visualization_folder": "visualizations_static_camera",
        "json_key": "keypoints",
        "visualization_suffix": ""
    }
}

EXPECTED_FRAMES = 100
EXPECTED_KEYPOINTS = 17

FIELDS = [
    "frame",
    "action",
    "joint_count",
    "image",
    "annotation",
    "visualization"
]

MANIFEST_PATH = BASE_DIR / "manifest.csv"


def find_dataset_root():
    for candidate in DATASET_CANDIDATES:
        if not candidate.is_dir():
            continue

        if all(
            (candidate / action / "images").is_dir()
            and (
                candidate / action /
                config["annotation_folder"]
            ).is_dir()
            and (
                candidate / action /
                config["visualization_folder"]
            ).is_dir()
            for action, config in ACTION_CONFIG.items()
        ):
            return candidate

    raise FileNotFoundError(
        "Could not locate Syndata_Output with all "
        "three expected action folder structures."
    )


def relative_path(path):
    return Path(
        os.path.relpath(path, BASE_DIR)
    ).as_posix()


def validate_annotation(path, action, frame, json_key):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if data.get("frame") != frame:
        raise ValueError(
            f"Incorrect frame number: {data.get('frame')}"
        )

    if data.get("action") != action:
        raise ValueError(
            f"Incorrect action: {data.get('action')}"
        )

    keypoints = data.get(json_key)

    if not isinstance(keypoints, dict):
        raise ValueError(
            f"Missing or invalid JSON field: {json_key}"
        )

    if len(keypoints) != EXPECTED_KEYPOINTS:
        raise ValueError(
            f"Expected {EXPECTED_KEYPOINTS} keypoints, "
            f"found {len(keypoints)}"
        )

    return len(keypoints)


def main():
    dataset_root = find_dataset_root()

    print("Dataset root:", dataset_root)
    print("Expected actions:", len(ACTION_CONFIG))
    print("Expected frames per action:", EXPECTED_FRAMES)

    records = []
    errors = []

    for action, config in ACTION_CONFIG.items():

        action_root = dataset_root / action
        image_folder = action_root / "images"

        annotation_folder = (
            action_root / config["annotation_folder"]
        )

        visualization_folder = (
            action_root / config["visualization_folder"]
        )

        print(f"\n========== {action.upper()} ==========")

        image_files = sorted(image_folder.glob("frame_*.png"))

        print("Images found:", len(image_files))

        if len(image_files) != EXPECTED_FRAMES:
            errors.append(
                f"{action}: expected {EXPECTED_FRAMES} images, "
                f"found {len(image_files)}"
            )

        action_records = 0

        for frame in range(1, EXPECTED_FRAMES + 1):

            image_path = image_folder / f"frame_{frame:04d}.png"

            annotation_path = (
                annotation_folder / f"frame_{frame:04d}.json"
            )

            visualization_path = (
                visualization_folder /
                f"frame_{frame:04d}"
                f"{config['visualization_suffix']}.png"
            )

            try:
                if not image_path.is_file():
                    raise FileNotFoundError(
                        f"Missing image: {image_path.name}"
                    )

                if not annotation_path.is_file():
                    raise FileNotFoundError(
                        f"Missing annotation: {annotation_path.name}"
                    )

                if not visualization_path.is_file():
                    raise FileNotFoundError(
                        f"Missing visualization: "
                        f"{visualization_path.name}"
                    )

                joint_count = validate_annotation(
                    annotation_path,
                    action,
                    frame,
                    config["json_key"]
                )

                records.append({
                    "frame": frame,
                    "action": action,
                    "joint_count": joint_count,
                    "image": relative_path(image_path),
                    "annotation": relative_path(annotation_path),
                    "visualization": relative_path(
                        visualization_path
                    )
                })

                action_records += 1

            except Exception as error:
                errors.append(
                    f"{action} frame {frame:04d}: {error}"
                )

        print("Valid records:", action_records)

    print("\n========== MANIFEST SUMMARY ==========")

    for action in ACTION_CONFIG:
        count = sum(
            record["action"] == action
            for record in records
        )
        print(f"{action}: {count} records")

    print("Total valid records:", len(records))
    print("Total errors:", len(errors))

    if errors:
        print("\nERROR DETAILS:")
        for error in errors:
            print("-", error)

        print(
            "\nMANIFEST NOT WRITTEN. "
            "Correct the errors before generating it."
        )
        return

    if len(records) != EXPECTED_FRAMES * len(ACTION_CONFIG):
        print("\nERROR: Unexpected total record count.")
        print("MANIFEST NOT WRITTEN.")
        return

    with open(
        MANIFEST_PATH,
        "w",
        newline="",
        encoding="utf-8"
    ) as csvfile:

        writer = csv.DictWriter(
            csvfile,
            fieldnames=FIELDS
        )

        writer.writeheader()
        writer.writerows(records)

    print("\nManifest saved:", MANIFEST_PATH)
    print("SUCCESS: All 300 records validated and written.")


if __name__ == "__main__":
    main()
