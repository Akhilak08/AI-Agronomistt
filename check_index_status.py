import json
import faiss
from pathlib import Path

root = Path("models")

index_path = root / "agriculture.index"
metadata_path = root / "agriculture_metadata.json"

print("\n===== CURRENT FAISS INDEX =====")

try:
    index = faiss.read_index(str(index_path))
    print("Index loaded successfully")
    print("Number of vectors:", index.ntotal)
    print("Embedding dimensions:", index.d)
except Exception as e:
    print("INDEX ERROR:", e)

print("\n===== CURRENT METADATA =====")

try:
    with open(metadata_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    print("Metadata loaded successfully")

    if isinstance(metadata, list):
        print("Metadata records:", len(metadata))
    elif isinstance(metadata, dict):
        print("Metadata keys:", list(metadata.keys()))

        for key, value in metadata.items():
            if isinstance(value, list):
                print(f"{key}: {len(value)} records")
except Exception as e:
    print("METADATA ERROR:", e)

print("\n===== ORIGINAL ENGLISH BACKUP =====")

try:
    backup = faiss.read_index(
        str(root / "backups" / "agriculture_en_backup.index")
    )
    print("Backup vectors:", backup.ntotal)
    print("Backup dimensions:", backup.d)
except Exception as e:
    print("BACKUP ERROR:", e)
