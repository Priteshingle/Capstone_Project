
from app.ingestion.video.frame_filter import filter_duplicate_frames

filtered_frames = filter_duplicate_frames(
    frames_dir="data/extracted_frames",
    output_dir="data/filtered_frames",
    threshold=5
)

print(f"\nFinal selected frames: {len(filtered_frames)}")
