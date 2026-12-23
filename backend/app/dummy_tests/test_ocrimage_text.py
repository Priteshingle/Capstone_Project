from pathlib import Path
from app.ingestion.video.ocr_exractor import extract_text_from_frames


# Folder containing extracted frames
frames_dir = Path("data/filtered_frames")

# Get all extracted images
frame_files = sorted(frames_dir.glob("*.jpg"))

if not frame_files:
    raise FileNotFoundError("No frames found!")


# Prepare frame information
frames = []

for frame_path in frame_files:
    timestamp = float(
        frame_path.stem.replace("frame_", "")
    )

    frames.append({
        "frame_path": str(frame_path),
        "timestamp": timestamp
    })


# Extract text using OCR
print(f"\nTotal frames found: {len(frames)}")
print("\nStarting OCR...")

ocr_results = extract_text_from_frames(frames)


# Save OCR results
output_path = Path("data/extracted_frames/ocr_results.txt")

with open(output_path, "w", encoding="utf-8") as file:
    for result in ocr_results:
        file.write(
            f"\n[Timestamp: {result['timestamp']:.2f}s]\n"
        )
        file.write(result["text"] + "\n")


print(f"\nOCR completed!")
print(f"Frames processed: {len(ocr_results)}")
print(f"Results saved at: {output_path}")