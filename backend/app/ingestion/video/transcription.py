from faster_whisper import WhisperModel
from langchain_core.documents import Document
from pathlib import Path


model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)


def transcribe_audio(audio_path: str) -> list[Document]:

    segments, info = model.transcribe(
        audio_path,
        beam_size=5,
        vad_filter=True
    )

    documents = []

    for segment in segments:

        documents.append(
            Document(
                page_content=segment.text.strip(),
                metadata={
                    "source": Path(audio_path).name,
                    "file_type": "meeting_transcript",
                    "start_time": segment.start,
                    "end_time": segment.end
                }
            )
        )

    return documents