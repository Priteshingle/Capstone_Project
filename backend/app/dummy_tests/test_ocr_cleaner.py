
import re
from pathlib import Path

from app.ingestion.video.ocr_cleaner import clean_ocr_results


# Existing OCR output
input_path = Path("data/extracted_frames/ocr_results.txt")

# New cleaned output
output_path = Path("data/extracted_frames/cleaned_ocr_results.txt")


if not input_path.exists():
    raise FileNotFoundError(f"OCR file not found: {input_path}")


# Read existing OCR output
content = input_path.read_text(encoding="utf-8")


# Split OCR content into timestamp-based records
blocks = re.split(r"\[Timestamp:\s*([\d.]+)s\]", content)

ocr_results = []

for index in range(1, len(blocks), 2):

    timestamp = float(blocks[index])
    text = blocks[index + 1].strip()

    ocr_results.append({
        "timestamp": timestamp,
        "text": text
    })


print(f"Original OCR records: {len(ocr_results)}")


# Clean OCR results
cleaned_results = clean_ocr_results(ocr_results)


# Save cleaned results
with open(output_path, "w", encoding="utf-8") as file:

    for result in cleaned_results:

        file.write(
            f"\n[Timestamp: {result['timestamp']:.2f}s]\n"
        )

        file.write(result["text"] + "\n")


print(f"Cleaned OCR records: {len(cleaned_results)}")
print(f"Removed records: {len(ocr_results) - len(cleaned_results)}")
print(f"Saved at: {output_path}")
