
import json
from pathlib import Path

# ==========================================
# SYNDATA-FIT
# JOGGING - ANNOTATION VALIDATION
# READ-ONLY VALIDATION
# ==========================================

ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ANNOTATION_FOLDER = (
    ROOT / "jogging" / "annotations_camera_test"
)


IMAGE_FOLDER = ROOT / "jogging" / "images"

TOTAL_FRAMES = 100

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
    "hips",
}

# ==========================================
# INITIAL CHECKS
# ==========================================

if not ANNOTATION_FOLDER.exists():
    raise FileNotFoundError(
        f"Annotation folder not found: {ANNOTATION_FOLDER}"
    )

if not IMAGE_FOLDER.exists():
    raise FileNotFoundError(
        f"Image folder not found: {IMAGE_FOLDER}"
    )

json_files = sorted(
    ANNOTATION_FOLDER.glob("*.json")
)

print("\n========== SYNDATA-FIT VALIDATION ==========")

print("Action: jogging")
print("Annotation folder:", ANNOTATION_FOLDER)
print("Expected frames:", TOTAL_FRAMES)
print("Found JSON files:", len(json_files))

# ==========================================
# VALIDATION COUNTERS
# ==========================================

valid_files = 0
invalid_files = []
missing_images = []
wrong_keypoints = []
invalid_coordinates = []
invalid_visibility = []
wrong_metadata = []

total_visible = 0
total_outside = 0
total_keypoints = 0

# ==========================================
# VALIDATE EACH FRAME
# ==========================================

for frame in range(1, TOTAL_FRAMES + 1):

    filename = f"frame_{frame:04d}.json"
    json_path = ANNOTATION_FOLDER / filename
    image_path = IMAGE_FOLDER / f"frame_{frame:04d}.png"

    if not json_path.exists():
        invalid_files.append(
            f"{filename}: missing JSON file"
        )
        continue

    if not image_path.exists():
        missing_images.append(
            f"frame_{frame:04d}.png"
        )

    try:
        with json_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

    except Exception as error:
        invalid_files.append(
            f"{filename}: JSON read error - {error}"
        )
        continue

    frame_valid = True

    # Check metadata
    if data.get("frame") != frame:
        wrong_metadata.append(
            f"{filename}: incorrect frame number"
        )
        frame_valid = False

    if data.get("action") != "jogging":
        wrong_metadata.append(
            f"{filename}: incorrect action"
        )
        frame_valid = False

    joints = data.get("joints")

    if not isinstance(joints, dict):
        invalid_files.append(
            f"{filename}: missing or invalid joints object"
        )
        continue

    # Check keypoint names
    actual_keypoints = set(joints.keys())

    if actual_keypoints != EXPECTED_KEYPOINTS:
        wrong_keypoints.append({
            "file": filename,
            "missing": sorted(
                EXPECTED_KEYPOINTS - actual_keypoints
            ),
            "extra": sorted(
                actual_keypoints - EXPECTED_KEYPOINTS
            ),
        })
        frame_valid = False

    # Validate each keypoint
    for name, joint in joints.items():

        total_keypoints += 1

        if not isinstance(joint, dict):
            invalid_files.append(
                f"{filename}: {name} is not an object"
            )
            frame_valid = False
            continue

        coords_3d = joint.get("3d")
        coords_2d = joint.get("2d")
        in_frame = joint.get("in_frame")

        # Check coordinate structure and numeric values
        coordinates_valid = True

        for label, coords, expected_length in [
            ("3d", coords_3d, 3),
            ("2d", coords_2d, 2),
        ]:

            if (
                not isinstance(coords, list)
                or len(coords) != expected_length
                or any(
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    for value in coords
                )
            ):
                invalid_coordinates.append(
                    f"{filename}: {name} has invalid {label} coordinates"
                )
                frame_valid = False
                coordinates_valid = False
                continue

            if not all(
                __import__("math").isfinite(value)
                for value in coords
            ):
                invalid_coordinates.append(
                    f"{filename}: {name} has non-finite {label} coordinates"
                )
                frame_valid = False
                coordinates_valid = False

        # Check visibility flag
        if not isinstance(in_frame, bool):
            invalid_visibility.append(
                f"{filename}: {name} has invalid in_frame value"
            )
            frame_valid = False

        elif coordinates_valid:
            if in_frame:
                total_visible += 1
            else:
                total_outside += 1

                # Outside-frame points should not be counted as visible
                if coords_2d is not None:
                    pass

    if frame_valid:
        valid_files += 1

# ==========================================
# FINAL REPORT
# ==========================================

print("\n========== VALIDATION REPORT ==========")

print("Expected JSON files:", TOTAL_FRAMES)
print("Found JSON files:", len(json_files))
print("Valid frame files:", valid_files)
print("Total keypoints checked:", total_keypoints)

print("Visible keypoints:", total_visible)
print("Outside-frame keypoints:", total_outside)

print("\n--- Issues ---")

print("Invalid JSON / structure:", len(invalid_files))
print("Missing images:", len(missing_images))
print("Keypoint naming errors:", len(wrong_keypoints))
print("Coordinate errors:", len(invalid_coordinates))
print("Visibility errors:", len(invalid_visibility))
print("Metadata errors:", len(wrong_metadata))

if invalid_files:
    print("\nInvalid files:")
    for item in invalid_files:
        print(item)

if missing_images:
    print("\nMissing images:")
    for item in missing_images:
        print(item)

if wrong_keypoints:
    print("\nKeypoint errors:")
    for item in wrong_keypoints:
        print(item)

if invalid_coordinates:
    print("\nCoordinate errors:")
    for item in invalid_coordinates:
        print(item)

if invalid_visibility:
    print("\nVisibility errors:")
    for item in invalid_visibility:
        print(item)

if wrong_metadata:
    print("\nMetadata errors:")
    for item in wrong_metadata:
        print(item)

print("\n========== FINAL STATUS ==========")

if (
    len(json_files) == TOTAL_FRAMES
    and valid_files == TOTAL_FRAMES
    and not invalid_files
    and not missing_images
    and not wrong_keypoints
    and not invalid_coordinates
    and not invalid_visibility
    and not wrong_metadata
    and total_keypoints == TOTAL_FRAMES * len(EXPECTED_KEYPOINTS)
):
    print("PASS: All jogging annotations passed validation.")
else:
    print("CHECK REQUIRED: Some validation checks failed.")

print("==================================")
