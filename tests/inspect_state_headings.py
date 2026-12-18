
from pathlib import Path
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PDF_PATH = (
    PROJECT_ROOT
    / "data"
    / "agriculture"
    / "ICAR En-Kharif Agro-Advisories for Farmers 2025.pdf"
)

PAGES_TO_CHECK = [1, 16, 17, 18, 47, 48, 49, 82, 83, 84, 108, 109, 110, 186, 187, 188, 258, 259, 260]

pdf = pymupdf.open(PDF_PATH)

for page_number in PAGES_TO_CHECK:
    if page_number > len(pdf):
        continue

    page = pdf[page_number - 1]
    lines = [
        line.strip()
        for line in page.get_text("text").splitlines()
        if line.strip()
    ]

    print("\n" + "=" * 65)
    print(f"PDF PAGE: {page_number}")
    print("=" * 65)

    for line in lines[:15]:
        print(line)

pdf.close()