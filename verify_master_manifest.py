
import csv
from pathlib import Path
from collections import Counter

PROJECT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\Syndata-Fit-Python"
)

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

MANIFEST = PROJECT / "master_manifest.csv"

missing = []
counts = Counter()
total = 0

print("\n========== MASTER MANIFEST VERIFICATION ==========")

with open(MANIFEST, "r", newline="", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for record in reader:

        total += 1
        action = record["action"]
        counts[action] += 1

        for column in ["image", "annotation", "visualization"]:

            path = DATASET / record[column]

            if not path.exists():
                missing.append(str(path))

print("\n========== VERIFICATION REPORT ==========")

print("Total records:", total)

for action, count in sorted(counts.items()):
    print(f"{action}: {count}")

print("Missing files:", len(missing))

if missing:
    for path in missing:
        print("MISSING:", path)

if total == 300 and not missing and len(counts) == 3:
    print("\nSUCCESS: All master manifest paths exist.")
else:
    print("\nWARNING: Verification needs attention.")

print("\n========== COMPLETED ==========")
