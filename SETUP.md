# Configuração do YouTube Shorts Bot

## Pré-requisitos

### 1. Python 3.11+
Baixe em https://python.org

### 2. FFmpeg
Baixe em https://ffmpeg.org/download.html  
Após instalar, adicione ao PATH do sistema (ou coloque o `ffmpeg.exe` na pasta do projeto).

### 3. Instalar dependências Python
```bash
pip install -r requirements.txt
```

---

## Configuração das APIs

### YouTube Data API v3 (busca e upload)

1. Acesse https://console.cloud.google.com
2. Crie um novo projeto (ex: "shorts-bot")
3. Vá em **APIs & Services → Library** e ative:
   - `YouTube Data API v3`
4. Vá em **APIs & Services → Credentials**:

**Para a chave de busca (API Key):**
- Clique em **Create Credentials → API Key**
- Copie a chave e cole em `YOUTUBE_API_KEY` no `.env`

**Para o upload (OAuth 2.0):**
- Clique em **Create Credentials → OAuth client ID**
- Tipo: **Desktop app**
- Baixe o JSON e salve como `client_secrets.json` na pasta do projeto
- Em **OAuth consent screen**, adicione seu e-mail como usuário de teste

### Anthropic API Key (Claude)
1. Acesse https://console.anthropic.com
2. Vá em **API Keys → Create Key**
3. Copie e cole em `ANTHROPIC_API_KEY` no `.env`

---

## Configuração do .env

Copie o arquivo de exemplo:

**Linux/Mac:**
```bash
cp .env.example .env
```

**Windows:**
```powershell
copy .env.example .env
```

Edite o `.env` com suas chaves:
```env
YOUTUBE_API_KEY=AIza...
ANTHROPIC_API_KEY=sk-ant-...
YOUTUBE_CLIENT_SECRETS_FILE=client_secrets.json
WHISPER_MODEL=base
MAX_VIDEOS_TO_PROCESS=2
CLIPS_PER_VIDEO=3
```

---

## Personalização

Edite `config.py` para ajustar o nicho do seu canal:

```python
SEARCH_QUERIES = [
    "seu tema aqui",
    "outro tema relacionado",
]
```

Exemplos por nicho:
- **Gaming:** `"highlights valorant", "melhores momentos free fire"`
- **Podcast:** `"flow podcast cortes", "podcast brasileiro polêmica"`
- **Futebol:** `"melhores gols semana", "lance polêmico campeonato"`

---

## Executar

```bash
python main.py
```

Na primeira execução, uma janela do navegador abrirá para autorizar o bot a postar no seu canal.

---

## Fluxo completo

```
1. Busca vídeos trending no YouTube (temas do config.py)
2. Baixa os vídeos com yt-dlp
3. Transcreve o áudio com Whisper (roda localmente)
4. Claude analisa a transcrição e encontra os melhores momentos
5. FFmpeg corta os clipes e converte para vertical 9:16
6. Sobe os Shorts para o seu canal automaticamente
```

---

## Executar automaticamente (agendamento)

**Windows (Task Scheduler):**
```
Tarefa agendada → Programa: python → Argumentos: C:\caminho\main.py → Repetir: diariamente
```

**Linux/Mac (cron):**
```bash
# Roda todo dia às 09:00
0 9 * * * cd /caminho/youtube-shorts-bot && python main.py
```
