
import asyncio
import json
import os
import time
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

load_dotenv()

# Database
db_url = os.getenv("DATABASE_URL", "sqlite:///./transcripts.db")

if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

engine = create_engine(
    db_url,
    connect_args={"check_same_thread": False}
    if db_url.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


class Transcription(Base):
    __tablename__ = "transcriptions"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    language = Column(String(32), default="auto")
    duration_sec = Column(Float, default=0)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class TranscriptionIn(BaseModel):
    text: str = Field(min_length=1)
    language: str = "auto"


def to_dict(t):
    return {
        "id": t.id,
        "text": t.text,
        "language": t.language,
        "duration_sec": t.duration_sec,
        "created_at": t.created_at.isoformat() if t.created_at else None,
    }


# FastAPI application
app = FastAPI(title="Speech to Text")


# CRUD APIs
@app.get("/api/transcriptions")
def list_all(q: str = "", db: Session = Depends(get_db)):
    query = db.query(Transcription)

    if q:
        query = query.filter(Transcription.text.ilike(f"%{q}%"))

    return [
        to_dict(t)
        for t in query.order_by(Transcription.id.desc()).all()
    ]


@app.post("/api/transcriptions", status_code=201)
def create(body: TranscriptionIn, db: Session = Depends(get_db)):
    t = Transcription(
        text=body.text.strip(),
        language=body.language
    )

    db.add(t)
    db.commit()
    db.refresh(t)

    return to_dict(t)


@app.put("/api/transcriptions/{tid}")
def update(tid: int, body: TranscriptionIn, db: Session = Depends(get_db)):
    t = db.get(Transcription, tid)

    if not t:
        raise HTTPException(404, "Transcription not found")

    t.text = body.text.strip()
    t.language = body.language

    db.commit()
    db.refresh(t)

    return to_dict(t)


@app.delete("/api/transcriptions/{tid}", status_code=204)
def delete(tid: int, db: Session = Depends(get_db)):
    t = db.get(Transcription, tid)

    if not t:
        raise HTTPException(404, "Transcription not found")

    db.delete(t)
    db.commit()


# Gemini Live WebSocket
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-transcribe-live")


@app.websocket("/ws/transcribe")
async def transcribe(ws: WebSocket):

    await ws.accept()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        await ws.send_json({
            "type": "error",
            "message": "GEMINI_API_KEY is missing."
        })
        await ws.close()
        return

    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            api_version="v1beta"
        )
    )

    config = types.LiveConnectConfig(
        response_modalities=["TEXT"],
        input_audio_transcription=types.AudioTranscriptionConfig(),
    )

    parts = []
    started = time.time()

    try:
        async with client.aio.live.connect(
            model=MODEL,
            config=config
        ) as session:

            async def send_audio():
                while True:
                    msg = await ws.receive()

                    if msg["type"] == "websocket.disconnect":
                        return

                    if msg.get("bytes"):
                        await session.send_realtime_input(
                            audio=types.Blob(
                                data=msg["bytes"],
                                mime_type="audio/pcm;rate=16000"
                            )
                        )

                    elif msg.get("text"):
                        data = json.loads(msg["text"])

                        if data.get("type") == "stop":
                            await session.send_realtime_input(
                                audio_stream_end=True
                            )
                            return

            async def receive_transcript():
                async for response in session.receive():
                    sc = response.server_content

                    if (
                        sc
                        and sc.input_transcription
                        and sc.input_transcription.text
                    ):
                        transcript = sc.input_transcription.text
                        parts.append(transcript)

                        await ws.send_json({
                            "type": "transcript",
                            "text": transcript
                        })

            receiver = asyncio.create_task(receive_transcript())

            try:
                await send_audio()
                await asyncio.sleep(2)
            finally:
                receiver.cancel()
                await asyncio.gather(
                    receiver,
                    return_exceptions=True
                )

    except WebSocketDisconnect:
        print("Browser disconnected.")

    except Exception as e:
        import traceback

        print("\nGEMINI LIVE API ERROR")
        print("Model:", MODEL)
        print("Error:", repr(e))
        traceback.print_exc()

        try:
            await ws.send_json({
                "type": "error",
                "message": str(e)
            })
        except Exception:
            pass

    full_text = "".join(parts).strip()

    if full_text:
        db = SessionLocal()

        try:
            t = Transcription(
                text=full_text,
                language="hi-en (auto)",
                duration_sec=round(time.time() - started, 1)
            )

            db.add(t)
            db.commit()
            db.refresh(t)

            await ws.send_json({
                "type": "saved",
                "item": to_dict(t)
            })

        except Exception as e:
            db.rollback()
            print("Database save error:", e)

        finally:
            db.close()

    try:
        await ws.close()
    except Exception:
        pass


# Frontend
@app.get("/")
def index():
    return FileResponse("static/index.html")


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)
