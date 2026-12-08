
import csv
from pathlib import Path
from collections import Counter

# ==========================================
# SYNDATA-FIT MASTER MANIFEST
# ==========================================

PROJECT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\Syndata-Fit-Python"
)

MANIFEST_FILES = [
    PROJECT / "manifest_walking.csv",
    PROJECT / "manifest_jumping_jacks.csv",
    PROJECT / "manifest_jogging_camera_test.csv"
]

OUTPUT = PROJECT / "master_manifest.csv"

EXPECTED_COUNTS = {
    "walking": 100,
    "jumping_jacks": 100,
    "jogging": 100
}

FIELDNAMES = [
    "frame",
    "action",
    "joint_count",
    "image",
    "annotation",
    "visualization"
]

all_records = []
errors = []

print("\n========== SYNDATA-FIT MASTER MANIFEST ==========")

# ==========================================
# READ INDIVIDUAL MANIFESTS
# ==========================================

for manifest_path in MANIFEST_FILES:

    print(f"\nReading: {manifest_path.name}")

    if not manifest_path.exists():
        errors.append(f"Manifest missing: {manifest_path.name}")
        continue

    try:
        with open(
            manifest_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            if reader.fieldnames != FIELDNAMES:
                errors.append(
                    f"{manifest_path.name}: Unexpected CSV columns"
                )
                continue

            records = list(reader)

        print("Records found:", len(records))

        all_records.extend(records)

    except Exception as e:
        errors.append(
            f"{manifest_path.name}: {str(e)}"
        )

# ==========================================
# CHECK ACTION COUNTS
# ==========================================

action_counts = Counter(
    record["action"] for record in all_records
)

print("\n========== ACTION COUNTS ==========")

for action, expected in EXPECTED_COUNTS.items():

    actual = action_counts.get(action, 0)

    print(f"{action}: {actual}")

    if actual != expected:
        errors.append(
            f"{action}: Expected {expected}, found {actual}"
        )

# ==========================================
# CHECK DUPLICATES AND RECORDS
# ==========================================

seen = set()

for record in all_records:

    action = record["action"]
    frame = record["frame"]

    key = (action, frame)

    if key in seen:
        errors.append(
            f"Duplicate record: {action}, frame {frame}"
        )

    seen.add(key)

    for column in FIELDNAMES:
        if not record.get(column):
            errors.append(
                f"Missing {column}: {action}, frame {frame}"
            )

# ==========================================
# WRITE MASTER MANIFEST
# ==========================================

if not errors and len(all_records) == 300:

    with open(
        OUTPUT,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )

        writer.writeheader()
        writer.writerows(all_records)

    print("\n========== FINAL REPORT ==========")

    print("Total records:", len(all_records))
    print("Walking:", action_counts["walking"])
    print("Jumping Jacks:", action_counts["jumping_jacks"])
    print("Jogging:", action_counts["jogging"])
    print("Errors:", len(errors))

    print("\nSUCCESS: Master manifest created.")
    print("Output:", OUTPUT)

else:

    print("\n========== ERRORS ==========")

    for error in errors:
        print("ERROR:", error)

    print("Master manifest was not created.")

print("\n========== PROCESS COMPLETED ==========")
