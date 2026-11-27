# Speech to Text (Hindi + English, real time)

Speak into the browser, see the transcript live, and manage saved transcripts (create, read, update, delete, search).

**Stack:** FastAPI, WebSocket, Gemini Live API (`gemini-3.1-flash-live-preview`, free tier), PostgreSQL via SQLAlchemy, plain HTML/JS frontend.

## How it works
1. The browser captures the mic, downsamples to 16 kHz 16-bit PCM with an AudioWorklet, and streams it over a WebSocket.
2. FastAPI relays the audio to the Gemini Live API with input transcription enabled and forwards transcript text back to the page as it arrives.
3. On stop, the full transcript is saved to the database and appears in the history list.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # add GEMINI_API_KEY (free at aistudio.google.com)
uvicorn main:app --reload
```
Open http://localhost:8000. Without `DATABASE_URL`, it uses a local SQLite file.

## Deploy (Render, free tier)
1. Push to GitHub.
2. Create a free **PostgreSQL** database on Render and copy its Internal Database URL.
3. Create a **Web Service** from the repo (Docker runtime) with env vars `GEMINI_API_KEY` and `DATABASE_URL`.
4. Microphone access needs HTTPS, which Render provides.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/transcriptions?q=` | List and search |
| POST | `/api/transcriptions` | Create |
| PUT | `/api/transcriptions/{id}` | Update |
| DELETE | `/api/transcriptions/{id}` | Delete |
| WS | `/ws/transcribe` | Stream audio, receive live text |

## Known limits
- Gemini Live is a conversational model, so transcription quality on mixed Hindi-English speech varies; replies are suppressed by a silent-listener prompt.
- Free-tier requests may be used by Google to improve its products.
- Not built: authentication, audio storage, an open-source (Whisper) fallback.
