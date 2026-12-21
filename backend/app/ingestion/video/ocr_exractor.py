import easyocr


reader = easyocr.Reader(["en"], gpu=False)



import easyocr
import cv2
from pathlib import Path

reader = easyocr.Reader(["en"], gpu=False)


def extract_text_from_frames(frames: list) -> list:

    ocr_results = []

    for index, frame in enumerate(frames, start=1):

        frame_path = frame["frame_path"]
        timestamp = frame["timestamp"]

        image = cv2.imread(str(frame_path))

        if image is None:
            continue

        # Resize large frames while maintaining aspect ratio
        height, width = image.shape[:2]

        max_width = 1280

        if width > max_width:
            scale = max_width / width

            image = cv2.resize(
                image,
                (max_width, int(height * scale))
            )

        # OCR extraction
        results = reader.readtext(
            image,
            detail=0,
            paragraph=True
        )

        extracted_text = " ".join(results)

        ocr_results.append({
            "timestamp": timestamp,
            "frame_path": str(frame_path),
            "text": extracted_text
        })

        print(f"Processed {index}/{len(frames)} frames")

    return ocr_results
