# BOM Extraction Challenge - Notes

## Approach
- Uses PyMuPDF to read PDF text and identify tables.
- Uses Tesseract OCR for scanned drawing pages.
- Uses Python to normalize extracted values and create JSON output.
- Keeps one JSON output file for each drawing set.

## Current Status
- Five output JSON files are present in the Output folder.
- All five files have been checked using score.py --validate.
- Set 2 and Set 5 received manual corrections.
- Set 1, Set 3 and Set 4 may still contain extraction errors.

## Known Limitations
- OCR can misread small, rotated or low-quality text.
- Complex table layouts and merged cells may cause incorrect field mapping.
- Some BOM rows or page detections may be missed or incorrectly included.
- Schema validation checks JSON structure, not extraction accuracy.

## Future Improvements
- Compare every extracted BOM against the original drawings.
- Improve OCR preprocessing and table detection.
- Add automated tests for different BOM layouts.
- Test the extractor on unseen drawing sets.
