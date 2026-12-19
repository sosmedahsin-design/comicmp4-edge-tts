

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI(title="COMICMP4 Edge TTS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class TTSRequest(BaseModel):
    text: str
    voice: str = "en-US-BrianMultilingualNeural"

@app.get("/")
async def home():
    return {
        "status": "online",
        "service": "COMICMP4 Edge TTS"
    }

@app.post("/tts")
async def generate_tts(request: TTSRequest):
    text = request.text.strip()

    if not text:
        raise HTTPException(400, "Teks kosong")

    if len(text) > 4000:
        raise HTTPException(
            400,
            "Maksimal 4000 karakter per permintaan"
        )

    allowed_voices = [
        "en-US-BrianMultilingualNeural",
        "id-ID-ArdiNeural",
        "id-ID-GadisNeural",
    ]

    if request.voice not in allowed_voices:
        raise HTTPException(400, "Suara tidak tersedia")

    try:
        communicator = edge_tts.Communicate(
            text,
            request.voice
        )

        audio = bytearray()

        async for chunk in communicator.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])

        if not audio:
            raise RuntimeError("Audio kosong")

        return Response(
            content=bytes(audio),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition":
                'attachment; filename="narasi.mp3"'
            },
        )

    except Exception as error:
        raise HTTPException(
            502,
            detail=f"TTS gagal: {str(error)[:200]}"
        )
