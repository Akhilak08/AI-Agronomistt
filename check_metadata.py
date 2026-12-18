import json
from collections import Counter
from pathlib import Path

path = Path("models/agriculture_metadata.json")

with open(path, "r", encoding="utf-8") as f:
    records = json.load(f)

print("\n===== METADATA VALIDATION =====")
print("Total records:", len(records))

if not records:
    print("ERROR: Metadata is empty.")
    raise SystemExit

print("\nFirst record keys:")
print(list(records[0].keys()))

print("\nFirst record:")
for key, value in records[0].items():
    if isinstance(value, str):
        print(f"{key}: {value[:250]}")
    else:
        print(f"{key}: {value}")

for field in ["source", "state", "crop", "language"]:
    counts = Counter(
        str(record.get(field, "Missing"))
        for record in records
    )
    print(f"\n===== {field.upper()} DISTRIBUTION =====")
    for name, count in counts.most_common(20):
        print(f"{name}: {count}")

print("\n===== TELUGU TEXT CHECK =====")
telugu_records = sum(
    1 for record in records
    if any("\u0c00" <= char <= "\u0c7f"
           for char in record.get("text", ""))
)

print("Records containing Telugu script:", telugu_records)
print("Metadata validation completed.")
