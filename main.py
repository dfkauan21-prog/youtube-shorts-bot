import os
import sys
from config import MAX_VIDEOS_TO_PROCESS, OUTPUT_DIR
from modules.searcher import search_trending_videos
from modules.downloader import download_video
from modules.transcriber import transcribe
from modules.analyzer import find_highlights
from modules.editor import process_clips
from modules.uploader import upload_all_clips


def validate_env():
    """Verifica se as variáveis de ambiente obrigatórias estão configuradas."""
    from config import YOUTUBE_API_KEY, ANTHROPIC_API_KEY
    missing = []
    if not YOUTUBE_API_KEY:
        missing.append("YOUTUBE_API_KEY")
    if not ANTHROPIC_API_KEY:
        missing.append("ANTHROPIC_API_KEY")
    if missing:
        print(f"[Config] Variáveis ausentes no .env: {', '.join(missing)}")
        print("Copie o arquivo .env.example para .env e preencha as chaves.")
        sys.exit(1)


def run():
    validate_env()
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("  YouTube Shorts Bot")
    print("=" * 60)

    # 1. Busca vídeos trending
    videos = search_trending_videos(max_results=MAX_VIDEOS_TO_PROCESS)
    if not videos:
        print("Nenhum vídeo encontrado. Tente ajustar os SEARCH_QUERIES no config.py.")
        return

    total_shorts_published = 0

    for video in videos:
        print(f"\n{'=' * 60}")
        print(f"Processando: {video['title']}")
        print(f"{'=' * 60}")

        # 2. Baixa o vídeo
        video_path = download_video(video)
        if not video_path:
            print(f"Pulando '{video['title']}' — erro no download.")
            continue

        # 3. Transcreve o áudio
        segments = transcribe(video_path)
        if not segments:
            print(f"Pulando '{video['title']}' — transcrição vazia.")
            continue

        # 4. Claude encontra os melhores momentos
        highlights = find_highlights(video, segments)
        if not highlights:
            print(f"Pulando '{video['title']}' — nenhum highlight detectado.")
            continue

        # 5. Corta e converte para vertical
        clips_with_files = process_clips(video_path, video["id"], highlights)
        if not clips_with_files:
            print(f"Pulando '{video['title']}' — erro na edição.")
            continue

        # 6. Faz upload para o YouTube
        published = upload_all_clips(clips_with_files, video["title"])
        total_shorts_published += len(published)

        print(f"\n{len(published)} Shorts publicados de '{video['title']}'")
        for vid_id in published:
            print(f"  https://www.youtube.com/shorts/{vid_id}")

    print(f"\n{'=' * 60}")
    print(f"Concluído! Total de Shorts publicados: {total_shorts_published}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    run()
