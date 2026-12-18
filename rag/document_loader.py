from pathlib import Path
import re
import shutil
import subprocess
import unicodedata
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AGRICULTURE_DATA = PROJECT_ROOT / "data" / "agriculture"

TESSERACT_CANDIDATES = [
    shutil.which("tesseract"),
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
]

# Heading variations used in the ICAR documents.
REGION_HEADINGS = {
    "Andaman & Nicobar Islands": [
        "Andaman & Nicobar Islands",
        "Andaman and Nicobar Islands",
    ],
    "Andhra Pradesh": ["Andhra Pradesh", "ఆంధ్రప్రదేశ్"],
    "Arunachal Pradesh": ["Arunachal Pradesh"],
    "Assam": ["Assam"],
    "Bihar": ["Bihar"],
    "Chhattisgarh": ["Chhattisgarh"],
    "Goa": ["Goa"],
    "Gujarat": ["Gujarat"],
    "Haryana & Delhi": ["Haryana & Delhi", "Haryana and Delhi"],
    "Himachal Pradesh": ["Himachal Pradesh"],
    "Jammu & Kashmir": [
        "Jammu & Kashmir",
        "Jammu and Kashmir",
    ],
    "Jharkhand": ["Jharkhand"],
    "Karnataka": ["Karnataka"],
    "Kerala": ["Kerala"],
    "Ladakh": ["Ladakh"],
    "Lakshadweep": ["Lakshadweep"],
    "Madhya Pradesh": ["Madhya Pradesh"],
    "Maharashtra": ["Maharashtra"],
    "Manipur": ["Manipur"],
    "Meghalaya": ["Meghalaya"],
    "Mizoram": ["Mizoram"],
    "Nagaland": ["Nagaland"],
    "Odisha": ["Odisha", "Orissa"],
    "Punjab": ["Punjab"],
    "Rajasthan": ["Rajasthan"],
    "Sikkim": ["Sikkim"],
    "Tamil Nadu": ["Tamil Nadu", "Tamil Nadu & Puducherry", "Tamil Nadu and Puducherry"],
    "Telangana": ["Telangana", "తెలంగాణ"],
    "Tripura": ["Tripura"],
    "Uttar Pradesh": ["Uttar Pradesh"],
    "Uttarakhand": ["Uttarakhand"],
    "West Bengal": ["West Bengal"],
}


def normalize_heading(line):
    """Normalize a line before comparing it with known headings."""
    line = line.strip().lower()
    line = re.sub(r"\s+", " ", line)
    return line.strip(" :.-")


HEADING_LOOKUP = {}

for region, aliases in REGION_HEADINGS.items():
    for alias in aliases:
        HEADING_LOOKUP[normalize_heading(alias)] = region


def detect_region_heading(line):
    """Return a region only when the complete line is a heading."""
    return HEADING_LOOKUP.get(normalize_heading(line))


def clean_extracted_text(text):
    """Normalize Unicode and remove invisible PDF control artifacts cleanly."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text)
    # Replace standalone zero-width characters not following Telugu virama (\u0c4d).
    text = re.sub(r"(?<!\u0c4d)[\u200c\u200d]+", " ", text)
    text = text.replace("\u200b", "").replace("\ufeff", "")
    return text.strip()


def find_tesseract_executable():
    """Return path to Tesseract executable if available."""
    for candidate in TESSERACT_CANDIDATES:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def extract_text_with_ocr(page, tesseract_exe):
    """Run OCR fallback on a scanned/image-only PDF page."""
    if not tesseract_exe:
        return ""
    try:
        pix = page.get_pixmap(dpi=200)
        png_bytes = pix.tobytes("png")
        proc = subprocess.run(
            [tesseract_exe, "stdin", "stdout", "-l", "eng", "--psm", "6"],
            input=png_bytes,
            capture_output=True,
            timeout=30,
        )
        if proc.returncode != 0:
            return ""
        return clean_extracted_text(proc.stdout.decode("utf-8", errors="ignore"))
    except Exception:
        return ""


def infer_pdf_default_region(pdf_path):
    """Infer default state when a PDF covers a single state without headings."""
    name_lower = pdf_path.name.lower()
    if "telangana" in name_lower:
        return "Telangana"
    return None


def split_page_into_regions(text, current_region):
    """
    Split page text whenever a standalone region heading appears.
    Handles both top-of-page headers and bottom-of-page region footers.
    """
    lines = text.splitlines()
    non_empty_indices = [idx for idx, ln in enumerate(lines) if ln.strip()]

    # If the only region heading on the page appears as the very last non-empty line,
    # it acts as a page footer for the preceding text on the same page.
    if non_empty_indices:
        last_idx = non_empty_indices[-1]
        footer_region = detect_region_heading(lines[last_idx])
        earlier_heading = any(
            detect_region_heading(lines[idx]) for idx in non_empty_indices[:-1]
        )
        if footer_region and not earlier_heading:
            body_text = "\n".join(lines).strip()
            sections = (
                [{"text": body_text, "state": footer_region}]
                if body_text
                else []
            )
            return sections, footer_region

    sections = []
    current_lines = []

    for line in lines:
        detected_region = detect_region_heading(line)

        if detected_region:
            if current_lines:
                section_text = "\n".join(current_lines).strip()
                if section_text:
                    sections.append({
                        "text": section_text,
                        "state": current_region,
                    })

            current_region = detected_region
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        section_text = "\n".join(current_lines).strip()
        if section_text:
            sections.append({
                "text": section_text,
                "state": current_region,
            })

    return sections, current_region


def load_pdf_documents(folder=AGRICULTURE_DATA):
    """Extract PDF text with OCR fallback and preserve regional section metadata."""
    documents = []
    pdf_files = sorted(Path(folder).rglob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return documents

    tesseract_exe = find_tesseract_executable()
    print(f"Found {len(pdf_files)} PDF file(s). OCR available: {bool(tesseract_exe)}")

    for pdf_path in pdf_files:
        print(f"\nReading: {pdf_path.name}")

        default_region = infer_pdf_default_region(pdf_path)
        current_region = default_region
        ocr_pages = []
        unextractable_pages = []
        blank_pages = []

        try:
            with pymupdf.open(pdf_path) as pdf:
                total_pages = len(pdf)

                for page_number, page in enumerate(pdf, start=1):
                    text = clean_extracted_text(page.get_text("text"))

                    if not text:
                        images = page.get_images()
                        if images:
                            ocr_text = extract_text_with_ocr(page, tesseract_exe)
                            if ocr_text:
                                text = ocr_text
                                ocr_pages.append(page_number)
                            else:
                                unextractable_pages.append(page_number)
                                continue
                        else:
                            blank_pages.append(page_number)
                            continue

                    sections, current_region = split_page_into_regions(
                        text,
                        current_region,
                    )

                    for section in sections:
                        documents.append({
                            "text": section["text"],
                            "source": pdf_path.name,
                            "page": page_number,
                            "state": section["state"] or default_region,
                        })

                print(
                    f"  Pages: {total_pages} | Extracted sections: "
                    f"{sum(1 for d in documents if d['source'] == pdf_path.name)}"
                )
                if ocr_pages:
                    print(f"  OCR-extracted pages: {ocr_pages}")
                if unextractable_pages:
                    print(
                        "  Image-only/non-text pages (no OCR text detected): "
                        f"{unextractable_pages}"
                    )
                if blank_pages:
                    print(f"  Blank pages: {blank_pages}")

        except Exception as error:
            print(f"Could not read {pdf_path.name}: {error}")

    print(f"\nExtracted {len(documents)} regional text section(s) total.")

    region_counts = {}
    for document in documents:
        region = document["state"] or "Unknown"
        region_counts[region] = region_counts.get(region, 0) + 1

    print("\nSections grouped by region:")
    for region, count in sorted(region_counts.items()):
        print(f"{region}: {count} section(s)")

    return documents


if __name__ == "__main__":
    documents = load_pdf_documents()

    if documents:
        print("\nFirst extracted section:")
        print(documents[0]["text"][:700])

        print("\nMetadata:")
        print("Source:", documents[0]["source"])
        print("Page:", documents[0]["page"])
        print("State:", documents[0]["state"])
