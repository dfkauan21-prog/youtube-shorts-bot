from faster_whisper import WhisperModel
from config import WHISPER_MODEL


_model: WhisperModel | None = None


def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        print(f"[Transcriber] Carregando modelo Whisper '{WHISPER_MODEL}'...")
        _model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    return _model


def transcribe(video_path: str) -> list[dict]:
    """
    Transcreve o áudio do vídeo.
    Retorna lista de segmentos: [{"start": float, "end": float, "text": str}]
    """
    print(f"[Transcriber] Transcrevendo: {video_path}")
    model = _get_model()

    segments, info = model.transcribe(
        video_path,
        beam_size=5,
        language=None,  # detecção automática de idioma
        vad_filter=True,  # remove silêncio automaticamente
    )

    result = []
    for seg in segments:
        result.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })

    print(f"[Transcriber] {len(result)} segmentos transcritos. Idioma detectado: {info.language}")
    return result
