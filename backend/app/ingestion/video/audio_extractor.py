import subprocess
from pathlib import Path


def extract_audio(video_path:str)->str:
    video_path = Path(video_path)

    audio_path = video_path.with_suffix(".wav")


    command = [
        "ffmpeg",
        "-i", str(video_path),
        "-vn",#Ignore video frames.
        "-ac", "1",#Convert to mono audio.
        "-ar", "16000",#Set audio sampling rate to 16 kHz.
        "-c:a", "pcm_s16le",#Produce WAV audio.
        str(audio_path),
        "-y"
    ]


    subprocess.run(
        command,
        check=True,
        capture_output=True
    )

    return str(audio_path)