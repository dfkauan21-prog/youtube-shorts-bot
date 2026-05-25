import os
import subprocess
from config import OUTPUT_DIR


def _run_ffmpeg(cmd: list[str]) -> bool:
    """Executa um comando FFmpeg e retorna True se bem-sucedido."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[Editor] FFmpeg erro:\n{result.stderr}")
            return False
        return True
    except FileNotFoundError:
        print("[Editor] FFmpeg não encontrado. Instale em https://ffmpeg.org/download.html")
        return False


def cut_and_convert_to_vertical(
    video_path: str,
    video_id: str,
    clip: dict,
    clip_index: int,
) -> str | None:
    """
    Corta o clipe e converte para formato vertical 9:16 (1080x1920) para YouTube Shorts.
    Adiciona fundo desfocado (blur) para preencher as laterais se o vídeo for horizontal.
    Retorna o caminho do arquivo do clipe ou None em caso de erro.
    """
    clip_dir = os.path.join(OUTPUT_DIR, video_id, "clips")
    os.makedirs(clip_dir, exist_ok=True)

    safe_title = "".join(c if c.isalnum() or c in " -_" else "" for c in clip["title"])[:40]
    output_path = os.path.join(clip_dir, f"short_{clip_index:02d}_{safe_title}.mp4")

    start = clip["start"]
    duration = clip["end"] - clip["start"]

    # Filtro FFmpeg: converte horizontal para vertical com fundo desfocado
    # 1. Split o vídeo em dois streams
    # 2. Um stream vira o fundo (escalado para 1080x1920, desfocado)
    # 3. Outro stream é o vídeo principal centralizado
    vf_filter = (
        "split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,boxblur=20:5[blurred];"
        "[fg]scale=1080:608:force_original_aspect_ratio=decrease,"
        "pad=1080:608:(ow-iw)/2:(oh-ih)/2[scaled];"
        "[blurred][scaled]overlay=(W-w)/2:(H-h)/2"
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-ss", str(start),
        "-i", video_path,
        "-t", str(duration),
        "-vf", vf_filter,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path,
    ]

    print(f"[Editor] Cortando clipe {clip_index}: [{start}s - {start + duration}s] → {output_path}")

    if _run_ffmpeg(cmd):
        print(f"[Editor] Clipe salvo: {output_path}")
        return output_path
    return None


def process_clips(video_path: str, video_id: str, clips: list[dict]) -> list[dict]:
    """Processa todos os clipes de um vídeo e retorna metadados com caminhos dos arquivos."""
    results = []
    for i, clip in enumerate(clips):
        clip_path = cut_and_convert_to_vertical(video_path, video_id, clip, i + 1)
        if clip_path:
            results.append({**clip, "file_path": clip_path})
    return results
