
from pathlib import Path
from app.ingestion.video.frame_extractor import extract_frames
from app.ingestion.video.audio_extractor import extract_audio
from app.ingestion.video.transcription import transcribe_audio
from app.ingestion.video.ocr_exractor import extract_text_from_frames


video_path = Path(
    r"data\FMP (2)\Client_Shared\Session on VLM-20231215_150341-Meeting Recording.mp4"
)



# Step 5: Extract text using OCR






# if not video_path.exists():
#     raise FileNotFoundError(f"Video not found: {video_path}")



# # Step 4: Extract video frames
# print("\nExtracting video frames...")

frames = extract_frames(
    video_path=str(video_path),
    output_dir="data/extracted_frames",
    interval_seconds=10
)


print("\nExtracting text from video frames...")

ocr_results = extract_text_from_frames(frames)

print(f"OCR frames processed: {len(ocr_results)}")

# Save OCR results
ocr_path = video_path.with_name(
    f"{video_path.stem}_ocr.txt"
)

with open(ocr_path, "w", encoding="utf-8") as file:
    for result in ocr_results:
        file.write(
            f"\n[Timestamp: {result['timestamp']:.2f}s]\n"
        )
        file.write(result["text"] + "\n")


# print(f"Frames extracted: {len(frames)}")

# print("\nVideo frame extraction completed!")


# # Step 1: Extract audio
# print("\nExtracting audio...")

# audio_path = extract_audio(str(video_path))

# print(f"Audio extracted: {audio_path}")


# # Step 2: Generate transcript
# print("\nGenerating transcript...")

# transcript_documents = transcribe_audio(audio_path)

# print(f"Transcript segments: {len(transcript_documents)}")


# # Step 3: Save transcript
# print("\nSaving transcript...")

# transcript_path = video_path.with_suffix(".txt")

# with open(transcript_path, "w", encoding="utf-8") as file:
#     for doc in transcript_documents:
#         start = doc.metadata["start_time"]
#         end = doc.metadata["end_time"]

#         file.write(
#             f"[{start:.2f}s - {end:.2f}s] "
#             f"{doc.page_content}\n"
#         )

# print(f"Transcript saved: {transcript_path}")

# print("\nVideo processing completed!")
