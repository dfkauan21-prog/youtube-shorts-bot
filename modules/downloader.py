import os
import yt_dlp
from config import OUTPUT_DIR


def download_video(video: dict) -> str | None:
    """Baixa o vídeo do YouTube e retorna o caminho do arquivo."""
    video_dir = os.path.join(OUTPUT_DIR, video["id"])
    os.makedirs(video_dir, exist_ok=True)

    output_path = os.path.join(video_dir, "original.%(ext)s")

    ydl_opts = {
        "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",
        "outtmpl": output_path,
        "merge_output_format": "mp4",
        "quiet": False,
        "no_warnings": False,
        "writesubtitles": False,
    }

    print(f"[Downloader] Baixando: {video['title']}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video["url"]])
    except Exception as e:
        print(f"[Downloader] Erro ao baixar {video['url']}: {e}")
        return None

    for fname in os.listdir(video_dir):
        if fname.startswith("original") and fname.endswith(".mp4"):
            full_path = os.path.join(video_dir, fname)
            print(f"[Downloader] Arquivo salvo: {full_path}")
            return full_path

    print("[Downloader] Arquivo não encontrado após download.")
    return None
