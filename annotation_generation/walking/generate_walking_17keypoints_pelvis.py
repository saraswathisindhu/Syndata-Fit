
import json
from pathlib import Path
from copy import deepcopy

# ==========================================
# SYNDATA-FIT
# WALKING - 17 KEYPOINT ANNOTATIONS
# RAISED CENTRAL PELVIS - TRIANGLE SHAPE
# ==========================================

ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

INPUT_FOLDER = (
    ROOT / "walking" / "annotations_clean_v2"
)

OUTPUT_FOLDER = (
    ROOT / "walking" / "annotations_17keypoints_pelvis_triangle"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

EXPECTED_FRAMES = 100

# ==========================================
# PELVIS OFFSET
# ==========================================

# Raise pelvis above the hip midpoint in 3D
PELVIS_Z_OFFSET = 0.0484

# Raise pelvis in the image.
# Normalized image coordinates: smaller Y means higher.
PELVIS_2D_Y_OFFSET = 0.013

generated_count = 0
errors = []

# ==========================================
# VERIFY INPUT
# ==========================================

if not INPUT_FOLDER.exists():
    raise FileNotFoundError(INPUT_FOLDER)

files = sorted(INPUT_FOLDER.glob("frame_*.json"))

print("=" * 60)
print("WALKING: RAISED CENTRAL PELVIS GENERATION")
print("=" * 60)

print("Input files:", len(files))
print("Output folder:", OUTPUT_FOLDER)

if len(files) != EXPECTED_FRAMES:
    raise RuntimeError(
        f"Expected {EXPECTED_FRAMES} files, found {len(files)}"
    )

# ==========================================
# PROCESS ANNOTATIONS
# ==========================================

for annotation_file in files:

    try:
        with open(annotation_file, "r", encoding="utf-8") as f:
            original_data = json.load(f)

        # Preserve original annotations
        data = deepcopy(original_data)

        joints = data["keypoints"]

        if "left_hip" not in joints:
            raise ValueError("Missing left_hip")

        if "right_hip" not in joints:
            raise ValueError("Missing right_hip")

        if "pelvis" in joints:
            raise ValueError("Pelvis already exists")

        left_hip = joints["left_hip"]
        right_hip = joints["right_hip"]

        # --------------------------------------
        # CENTRAL PELVIS - 3D
        # --------------------------------------

        pelvis_3d = [
            round(
                (left_hip["3d"][i] + right_hip["3d"][i]) / 2,
                6
            )
            for i in range(3)
        ]

        # Raise central pelvis vertically
        pelvis_3d[2] = round(
            pelvis_3d[2] + PELVIS_Z_OFFSET,
            6
        )

        # --------------------------------------
        # CENTRAL PELVIS - 2D
        # --------------------------------------

        pelvis_2d = [
            round(
                (left_hip["2d"][0] + right_hip["2d"][0]) / 2,
                6
            ),
            round(
                (left_hip["2d"][1] + right_hip["2d"][1]) / 2
                - PELVIS_2D_Y_OFFSET,
                6
            )
        ]

        # --------------------------------------
        # IN-FRAME CHECK
        # --------------------------------------

        pelvis_in_frame = (
            left_hip["in_frame"]
            and right_hip["in_frame"]
            and 0.0 <= pelvis_2d[0] <= 1.0
            and 0.0 <= pelvis_2d[1] <= 1.0
        )

        # --------------------------------------
        # ADD CENTRAL PELVIS
        # --------------------------------------

        joints["pelvis"] = {
            "3d": pelvis_3d,
            "2d": pelvis_2d,
            "in_frame": bool(pelvis_in_frame)
        }

        if len(joints) != 17:
            raise ValueError(
                f"Expected 17 keypoints, found {len(joints)}"
            )

        # --------------------------------------
        # SAVE
        # --------------------------------------

        output_file = OUTPUT_FOLDER / annotation_file.name

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        generated_count += 1

        print(
            f"Frame {data.get('frame', generated_count):03d} | "
            f"Pelvis 3D: {pelvis_3d} | "
            f"Pelvis 2D: {pelvis_2d}"
        )

    except Exception as e:
        errors.append((annotation_file.name, str(e)))
        print("ERROR:", annotation_file.name, e)

# ==========================================
# FINAL REPORT
# ==========================================

print("\n" + "=" * 60)
print("WALKING PELVIS GENERATION REPORT")
print("=" * 60)

print("Expected frames:", EXPECTED_FRAMES)
print("Generated:", generated_count)
print("Errors:", len(errors))
print("Keypoints per frame: 17")
print("3D pelvis height offset:", PELVIS_Z_OFFSET)
print("2D pelvis vertical offset:", PELVIS_2D_Y_OFFSET)
print("Output:", OUTPUT_FOLDER)

if errors:
    print("\nERROR DETAILS:")
    for filename, message in errors:
        print(filename, ":", message)

if generated_count == EXPECTED_FRAMES and not errors:
    print("\nSUCCESS: All 100 annotations generated.")
