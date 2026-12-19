import os

from groq import Groq


def transcribe_with_groq(GROQ_API_KEY, audio_filepath, stt_model="whisper-large-v3"):
    """Transcribe an audio file with Groq."""
    client = Groq(api_key=GROQ_API_KEY or os.environ.get("GROQ_API_KEY"))
    with open(audio_filepath, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            file=(os.path.basename(audio_filepath), audio_file),
            model=stt_model,
        )
    return transcription.text
