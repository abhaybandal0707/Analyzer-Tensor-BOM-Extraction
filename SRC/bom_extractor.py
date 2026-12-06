import os
import re
import json
import io
import fitz
import pdfplumber
import pytesseract
from PIL import Image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "Generated_Output")

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

PDF_FILES = [
    "drawing-set-1.pdf",
    "drawing-set-2.pdf",
    "drawing-set-3.pdf",
    "drawing-set-4.pdf",
    "drawing-set-5-scanned.pdf",
]

def clean(value):
    if value is None:
        return None
    value = str(value).replace("\n", " ").strip()
    value = re.sub(r"\s+", " ", value)
    if value.upper() in ("", "-", "--", "—", "N/A", "NA", "NONE"):
        return None
    return value

def normalize_quantity(value):
    value = clean(value)
    if not value:
        return None
    upper = value.upper().replace(".", "")
    if upper in ("AR", "A/R", "AS REQ", "AS REQD", "AS REQUIRED"):
        return "AR"
    if upper in ("REF", "REFERENCE"):
        return "REF"
    match = re.search(r"\d+(?:[.,]\d+)?", value)
    if match:
        number = match.group().replace(",", ".")
        try:
            number = float(number)
            return int(number) if number.is_integer() else number
        except ValueError:
            pass
    return None

def get_page_text(page):
    text = page.get_text("text")
    if len(text.strip()) < 10:
        pix = page.get_pixmap(dpi=300)
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        text = pytesseract.image_to_string(image, lang="eng")
    return text

def find_assembly(text):
    patterns = [
        r"\b[A-Z]{2,}[A-Z0-9]*-\d{2,}(?:-\d{2,})+\b",
        r"\b[A-Z]{2,}\d{2,}-\d{3,}\b",
    ]
    for pattern in patterns:
        matches = re.findall(pattern, text.upper())
        if matches:
            return matches[-1]
    return None

def header_indices(row):
    labels = [str(x or "").lower().replace("\n", " ") for x in row]
    result = {}
    for i, label in enumerate(labels):
        if any(x in label for x in ("item", "find no", "pos.")):
            result.setdefault("item", i)
        if any(x in label for x in ("qty", "quantity")):
            result.setdefault("quantity", i)
        if any(x in label for x in ("part no", "part number", "article no", "identifying no")):
            result.setdefault("part_number", i)
        if any(x in label for x in ("description", "designation", "nomenclature")):
            result.setdefault("description", i)
        if any(x in label for x in ("material", "matl", "matl / spec")):
            result.setdefault("material", i)
        if "unit" in label:
            result.setdefault("unit", i)
        if "weight" in label:
            result.setdefault("weight_kg", i)
        if "level" in label or label.strip() == "lvl":
            result.setdefault("level", i)
        if "remark" in label:
            result.setdefault("remarks", i)
    return result

def make_row(cells, indexes):
    def cell(key):
        i = indexes.get(key)
        return clean(cells[i]) if i is not None and i < len(cells) else None

    item = cell("item")
    quantity = cell("quantity")
    part_number = cell("part_number")
    description = cell("description")
    material = cell("material")

    combined = " ".join(str(x or "") for x in cells).upper()
    if "DELETED" in combined or "CANCELLED" in combined or "OMITTED" in combined:
        return None

    if not any((item, quantity, part_number, description, material)):
        return None

    extra = {}
    for key in ("unit", "level", "weight_kg", "remarks"):
        value = cell(key)
        if value:
            extra[key] = value

    if quantity:
        unit_match = re.search(r"^\s*(\d+(?:[.,]\d+)?)\s+([A-Za-z]+)\s*$", quantity)
        if unit_match:
            quantity = unit_match.group(1)
            extra["unit"] = unit_match.group(2).upper()

    row = {
        "item": item,
        "part_number": part_number,
        "description": description,
        "material": material,
        "quantity": normalize_quantity(quantity),
        "extra": extra
    }
    return row

def extract_tables(page):
    found = []
    for strategy in ("lines", "text"):
        try:
            finder = page.find_tables(strategy=strategy)
            for table in finder.tables:
                data = table.extract()
                if data:
                    found.append(data)
        except Exception:
            continue
    return found

def extract_page_boms(page, text):
    tables = extract_tables(page)
    boms = []
    seen = set()

    for table in tables:
        for header_position, header in enumerate(table):
            indexes = header_indices(header)
            if not any(k in indexes for k in ("item", "quantity", "part_number", "description")):
                continue

            rows = []
            for cells in table[header_position + 1:]:
                if not cells:
                    continue
                row = make_row(cells, indexes)
                if row:
                    signature = json.dumps(row, sort_keys=True)
                    if signature not in seen:
                        seen.add(signature)
                        rows.append(row)

            if rows:
                boms.append({
                    "assembly": find_assembly(text),
                    "rows": rows
                })

    return boms

def process_pdf(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        print("[MISSING]", filename)
        return False

    print("\nProcessing:", filename)
    document = fitz.open(path)
    pages = []

    for page_number, page in enumerate(document, start=1):
        print("  Page", page_number, "/", len(document))
        text = get_page_text(page)
        boms = extract_page_boms(page, text)

        pages.append({
            "page": page_number,
            "boms": boms
        })

    document.close()

    result = {
        "file": filename,
        "pages": pages
    }

    output_name = filename.replace(".pdf", ".json")
    output_path = os.path.join(OUTPUT_DIR, output_name)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output:
        json.dump(result, output, indent=2, ensure_ascii=False)

    print("[SAVED]", output_path)
    print("[PAGES]", len(pages), "| [BOMs]", sum(len(p["boms"]) for p in pages))
    return True

def main():
    print("=" * 55)
    print("ANALYZER TENSOR - BOM EXTRACTION")
    print("=" * 55)

    success = 0
    for filename in PDF_FILES:
        if process_pdf(filename):
            success += 1

    print("\nCompleted:", success, "of", len(PDF_FILES), "PDF files")
    print("Output folder:", OUTPUT_DIR)
    print("Next: run the challenge validator.")

if __name__ == "__main__":
    main()

