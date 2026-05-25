import os
import json
import time
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
from config import (
    YOUTUBE_CLIENT_SECRETS_FILE,
    YOUTUBE_TOKEN_FILE,
    YOUTUBE_UPLOAD_SCOPES,
)


def _get_authenticated_service():
    """Autentica via OAuth2 e retorna o serviço YouTube."""
    credentials = None

    if os.path.exists(YOUTUBE_TOKEN_FILE):
        with open(YOUTUBE_TOKEN_FILE, "r") as f:
            token_data = json.load(f)
        credentials = google.oauth2.credentials.Credentials(
            token=token_data.get("token"),
            refresh_token=token_data.get("refresh_token"),
            token_uri=token_data.get("token_uri"),
            client_id=token_data.get("client_id"),
            client_secret=token_data.get("client_secret"),
            scopes=YOUTUBE_UPLOAD_SCOPES,
        )

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                YOUTUBE_CLIENT_SECRETS_FILE,
                YOUTUBE_UPLOAD_SCOPES,
            )
            credentials = flow.run_local_server(port=0)

        with open(YOUTUBE_TOKEN_FILE, "w") as f:
            json.dump({
                "token": credentials.token,
                "refresh_token": credentials.refresh_token,
                "token_uri": credentials.token_uri,
                "client_id": credentials.client_id,
                "client_secret": credentials.client_secret,
            }, f)

    return build("youtube", "v3", credentials=credentials)


def upload_short(clip: dict, source_video_title: str) -> str | None:
    """
    Faz upload de um Short para o YouTube.
    Retorna o ID do vídeo publicado ou None em caso de erro.
    """
    youtube = _get_authenticated_service()

    description = (
        f"{clip['description']}\n\n"
        f"Trecho de: {source_video_title}\n\n"
        f"#Shorts #{'#'.join(clip.get('tags', []))}"
    )

    tags = clip.get("tags", []) + ["Shorts", "viral", "highlights"]

    body = {
        "snippet": {
            "title": clip["title"],
            "description": description,
            "tags": tags,
            "categoryId": "22",  # People & Blogs — ajuste se quiser outra categoria
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        clip["file_path"],
        mimetype="video/mp4",
        resumable=True,
        chunksize=1024 * 1024 * 5,  # 5MB por chunk
    )

    print(f"[Uploader] Enviando: {clip['title']}")

    request = youtube.videos().insert(
        part=",".join(body.keys()),
        body=body,
        media_body=media,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            pct = int(status.progress() * 100)
            print(f"[Uploader] Progresso: {pct}%")

    video_id = response.get("id")
    video_url = f"https://www.youtube.com/shorts/{video_id}"
    print(f"[Uploader] Publicado: {video_url}")

    # Pausa entre uploads para evitar rate limiting
    time.sleep(5)

    return video_id


def upload_all_clips(clips: list[dict], source_video_title: str) -> list[str]:
    """Faz upload de todos os clipes e retorna os IDs publicados."""
    published_ids = []
    for clip in clips:
        video_id = upload_short(clip, source_video_title)
        if video_id:
            published_ids.append(video_id)
    return published_ids
