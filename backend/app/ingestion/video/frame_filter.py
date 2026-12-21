
import cv2
from pathlib import Path


def calculate_phash(image_path: str):
    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")

    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    
    resized = cv2.resize(gray, (32, 32))

    
    dct = cv2.dct(resized.astype("float32"))

    # Take low-frequency 8x8 values
    dct_low = dct[:8, :8]

   
    values = dct_low.flatten()[1:]
    median = values.mean()

   
    return dct_low.flatten() > median


def compare_hashes(hash1, hash2):
    return int((hash1 != hash2).sum())


def filter_duplicate_frames(
    frames_dir: str,
    output_dir: str = "data/filtered_frames",
    threshold: int = 5):

    
    frames_dir = Path(frames_dir)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    frame_files = sorted(frames_dir.glob("frame_*.jpg"))

    if not frame_files:
        raise FileNotFoundError("No frames found!")

    selected_frames = []
    previous_hash = None

    for frame_path in frame_files:

        current_hash = calculate_phash(frame_path)

        # Always keep the first frame
        if previous_hash is None:
            selected_frames.append(frame_path)
            previous_hash = current_hash
            continue

        difference = compare_hashes(
            previous_hash,
            current_hash
        )

        # Keep only visually different frames
        if difference > threshold:

            selected_frames.append(frame_path)
            previous_hash = current_hash

    # Copy selected frames to a separate folder
    for frame_path in selected_frames:
        destination = output_dir / frame_path.name

        image = cv2.imread(str(frame_path))
        cv2.imwrite(str(destination), image)

    print("\nFrame filtering completed!")
    print(f"Original frames: {len(frame_files)}")
    print(f"Filtered frames: {len(selected_frames)}")
    print(f"Removed frames: {len(frame_files) - len(selected_frames)}")

    return selected_frames
