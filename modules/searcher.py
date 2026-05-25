import random
from googleapiclient.discovery import build
from config import YOUTUBE_API_KEY, SEARCH_QUERIES, MIN_VIDEO_DURATION_SECONDS, MAX_VIDEO_DURATION_SECONDS


def _duration_to_seconds(iso_duration: str) -> int:
    """Converte duração ISO 8601 (PT1H30M15S) para segundos."""
    import re
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration)
    if not match:
        return 0
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


def search_trending_videos(max_results: int = 5) -> list[dict]:
    """Busca vídeos longos e populares no YouTube com base nos temas configurados."""
    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    query = random.choice(SEARCH_QUERIES)
    print(f"[Searcher] Buscando vídeos com tema: '{query}'")

    search_response = youtube.search().list(
        q=query,
        part="id,snippet",
        maxResults=20,
        type="video",
        videoDuration="long",  # mais de 20 minutos
        order="viewCount",
        relevanceLanguage="pt",
    ).execute()

    video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]

    if not video_ids:
        print("[Searcher] Nenhum vídeo encontrado.")
        return []

    details_response = youtube.videos().list(
        part="snippet,contentDetails,statistics",
        id=",".join(video_ids),
    ).execute()

    videos = []
    for item in details_response.get("items", []):
        duration_str = item["contentDetails"]["duration"]
        duration_sec = _duration_to_seconds(duration_str)

        if not (MIN_VIDEO_DURATION_SECONDS <= duration_sec <= MAX_VIDEO_DURATION_SECONDS):
            continue

        videos.append({
            "id": item["id"],
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
            "duration_seconds": duration_sec,
            "views": int(item["statistics"].get("viewCount", 0)),
            "url": f"https://www.youtube.com/watch?v={item['id']}",
        })

    videos.sort(key=lambda v: v["views"], reverse=True)
    selected = videos[:max_results]

    print(f"[Searcher] {len(selected)} vídeos selecionados.")
    for v in selected:
        print(f"  - {v['title']} ({v['duration_seconds'] // 60} min, {v['views']:,} views)")

    return selected
