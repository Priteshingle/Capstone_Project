import cv2
from pathlib import Path


def extract_frames(video_path:str,output_dir:str="data/extracted_frames",interval_seconds:int=10)->list:


    video_path = Path(video_path)
    output_dir = Path(output_dir)


    output_dir.mkdir(parents=True, exist_ok=True)

    capture = cv2.VideoCapture(str(video_path))

    if not capture.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        capture.release()
        raise ValueError("Unable to determine video FPS.")


    frame_interval = int(fps * interval_seconds)


    frame_number = 0
    extracted_frames = []


    while True:
        success, frame = capture.read()


        if not success:
            break

        if frame_number % frame_interval == 0:
            timestamp = frame_number / fps

            frame_path = output_dir / (
                f"frame_{timestamp:.2f}.jpg"
            )

            cv2.imwrite(str(frame_path), frame)

            extracted_frames.append({
                "frame_path": str(frame_path),
                "timestamp": timestamp
            })

        frame_number += 1

    capture.release()

    return extracted_frames
