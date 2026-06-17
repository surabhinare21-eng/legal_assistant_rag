import whisper
import os
import tempfile

_whisper_model = None

def get_whisper():
    global _whisper_model
    if _whisper_model is None:
        model_size = os.getenv("WHISPER_MODEL", "medium")
        _whisper_model = whisper.load_model(model_size)
    return _whisper_model

def transcribe_audio(audio_file_path: str) -> dict:
    """
    Transcribe an audio file.
    Supports: mp3, mp4, wav, m4a, ogg, webm
    """
    model = get_whisper()
    result = model.transcribe(
        audio_file_path,
        language="en",
        task="transcribe",
        fp16=False   # set True if GPU available
    )
    return {
        "text": result["text"].strip(),
        "language": result.get("language", "en"),
        "segments": result.get("segments", [])
    }
