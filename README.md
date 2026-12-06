Analyzer Tensor - BOM Extraction

A Python-based tool to extract Bill of Materials (BOM) tables from engineering drawing PDFs using PyMuPDF and Tesseract OCR.



Features

\- Processes multiple PDF drawing sets.

\- Extracts PDF text and detects tables.

\- Uses Tesseract OCR for scanned pages.

\- Exports structured JSON output.



Project Structure

\- SRC/bom\_extractor.py - Main extraction script.

\- SRC/ocr\_engine.py - OCR helper module.

\- Output/ - Final JSON output files.

\- score.py - Output validator.

\- NOTES.md - Approach and limitations.

\- requirements.txt - Python dependencies.



Requirements

\- Python 3.10 or later.

\- Tesseract OCR 5.x.



Installation

Install dependencies using:



py -m pip install -r requirements.txt



Install Tesseract OCR separately.



Run

Place the drawing PDFs in the project root and run:



py SRC/bom\_extractor.py



Generated files are saved in Generated\_Output/.



Validate

py score.py --validate Output



Limitations

\- OCR may misread small or unclear text.

\- Complex table layouts may affect extraction.

\- Some BOM rows or pages may be missed.

\- Validation checks JSON structure, not extraction accuracy.



Submission

The five final JSON files are available in Output/. The submission ZIP is maintained separately.

