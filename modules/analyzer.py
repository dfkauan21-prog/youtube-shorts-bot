import json
import anthropic
from config import ANTHROPIC_API_KEY, CLIPS_PER_VIDEO, MIN_CLIP_SECONDS, MAX_CLIP_SECONDS


_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def _format_transcript(segments: list[dict]) -> str:
    lines = []
    for seg in segments:
        start = int(seg["start"])
        lines.append(f"[{start}s] {seg['text']}")
    return "\n".join(lines)


def find_highlights(video: dict, segments: list[dict]) -> list[dict]:
    """
    Usa Claude para identificar os melhores momentos do vídeo para Shorts.
    Retorna lista de clipes: [{"start": int, "end": int, "title": str, "description": str, "tags": list}]
    """
    print(f"[Analyzer] Analisando highlights com Claude...")

    transcript_text = _format_transcript(segments)

    # Limita o transcript para não exceder o contexto (máx ~100k chars)
    if len(transcript_text) > 80000:
        transcript_text = transcript_text[:80000] + "\n... [transcript truncado]"

    prompt = f"""Você é um especialista em criar conteúdo viral para YouTube Shorts.

Analise a transcrição abaixo do vídeo "{video['title']}" ({video['duration_seconds'] // 60} minutos) e identifique os {CLIPS_PER_VIDEO} melhores momentos para transformar em Shorts de {MIN_CLIP_SECONDS} a {MAX_CLIP_SECONDS} segundos.

Critérios para um bom Short:
- Momento engraçado, surpreendente, polêmico ou emocionante
- Começa e termina de forma natural (não corta no meio de uma frase)
- Tem ganchos que prendem a atenção nos primeiros 3 segundos
- Pode ser entendido sem contexto do vídeo completo

TRANSCRIÇÃO (formato [segundos] texto):
{transcript_text}

Responda SOMENTE com um JSON válido no seguinte formato (sem texto antes ou depois):
{{
  "clips": [
    {{
      "start": <segundo de início como inteiro>,
      "end": <segundo de fim como inteiro>,
      "title": "<título chamativo para o Short, máx 70 chars, em português>",
      "description": "<descrição de 2-3 frases para o Short>",
      "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
    }}
  ]
}}"""

    client = _get_client()
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text.strip()

    try:
        data = json.loads(response_text)
        clips = data.get("clips", [])
    except json.JSONDecodeError:
        # Tenta extrair o JSON mesmo se houver texto extra
        import re
        match = re.search(r"\{.*\}", response_text, re.DOTALL)
        if match:
            data = json.loads(match.group())
            clips = data.get("clips", [])
        else:
            print("[Analyzer] Erro ao parsear resposta do Claude.")
            return []

    # Valida e ajusta a duração dos clipes
    valid_clips = []
    for clip in clips:
        duration = clip["end"] - clip["start"]
        if duration < MIN_CLIP_SECONDS:
            clip["end"] = clip["start"] + MIN_CLIP_SECONDS
        if duration > MAX_CLIP_SECONDS:
            clip["end"] = clip["start"] + MAX_CLIP_SECONDS
        valid_clips.append(clip)

    print(f"[Analyzer] {len(valid_clips)} highlights identificados:")
    for i, clip in enumerate(valid_clips):
        print(f"  {i+1}. [{clip['start']}s-{clip['end']}s] {clip['title']}")

    return valid_clips
