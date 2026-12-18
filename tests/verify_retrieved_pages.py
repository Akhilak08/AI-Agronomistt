from pathlib import Path
import pymupdf

project_root = Path(__file__).resolve().parent.parent

pdf_path = (
    project_root
    / "data"
    / "agriculture"
    / "ICAR En-Kharif Agro-Advisories for Farmers 2025.pdf"
)

pdf = pymupdf.open(pdf_path)

pages_to_check = [17, 48, 83, 109, 187]

for page_number in pages_to_check:
    print("\n" + "=" * 60)
    print(f"ORIGINAL PDF PAGE: {page_number}")
    print("=" * 60)

    page = pdf[page_number - 1]
    print(page.get_text("text")[:2500])

pdf.close()