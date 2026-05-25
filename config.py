import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
YOUTUBE_CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
YOUTUBE_TOKEN_FILE = "token.json"

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
MAX_VIDEOS_TO_PROCESS = int(os.getenv("MAX_VIDEOS_TO_PROCESS", "2"))
CLIPS_PER_VIDEO = int(os.getenv("CLIPS_PER_VIDEO", "3"))

# Busca por vídeos trending — adicione ou remova temas conforme seu nicho
SEARCH_QUERIES = [
    "podcast brasileiro",
    "entrevista polêmica",
    "melhores momentos gaming",
    "highlights gameplay",
    "debate ao vivo",
]

MIN_VIDEO_DURATION_SECONDS = 20 * 60  # 20 minutos
MAX_VIDEO_DURATION_SECONDS = 3 * 60 * 60  # 3 horas

MIN_CLIP_SECONDS = 30
MAX_CLIP_SECONDS = 59  # YouTube Shorts exige menos de 60s

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

YOUTUBE_UPLOAD_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
