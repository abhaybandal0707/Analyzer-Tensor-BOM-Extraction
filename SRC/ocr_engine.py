
import pytesseract
import pymupdf as fitz
from PIL import Image
import io
import os

# Tesseract OCR Installation Path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_pdf(pdf_path):
    extracted_text = ""

    try:
        if not os.path.exists(pdf_path):
            print("Error: PDF file not found!")
            return ""

        pdf_document = fitz.open(pdf_path)

        print(f"Processing PDF: {pdf_path}")
        print(f"Total Pages: {len(pdf_document)}")

        for page_number, page in enumerate(pdf_document):

            print(f"Processing Page {page_number + 1}...")

            # First try normal PDF text extraction
            text = page.get_text("text")

            # If no readable text, use OCR
            if not text.strip():

                print("Scanned page detected. Running OCR...")

                pix = page.get_pixmap(dpi=300)

                image = Image.open(
                    io.BytesIO(pix.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                )

            extracted_text += (
                f"\n--- Page {page_number + 1} ---\n"
                + text
            )

        pdf_document.close()

        print("\nPDF Extraction Completed Successfully!")

        return extracted_text

    except Exception as error:
        print("PDF extraction error:", error)
        return ""


# Main Program

if __name__ == "__main__":

    pdf_path = "drawing-set-5-scanned.pdf"

    text = extract_text_from_pdf(pdf_path)

    output_path = "Output/ocr_extracted_text.txt"

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(text)

    print("\nOCR extraction completed!")
    print(f"Extracted text saved to: {output_path}")
    print(f"Total characters extracted: {len(text)}")

