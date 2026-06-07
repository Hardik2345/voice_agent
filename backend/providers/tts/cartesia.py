from __future__ import annotations

import asyncio
import io
import os
import wave

import httpx

from providers.tts.base import StreamingTtsProvider, TtsResult


class CartesiaTtsProvider(StreamingTtsProvider):
    name = "cartesia"

    def __init__(self) -> None:
        self.api_key = os.getenv("CARTESIA_API_KEY")
        self.model_id = os.getenv("CARTESIA_MODEL_ID", "sonic-3.5")
        self.voice_id = os.getenv("CARTESIA_VOICE_ID", "6ccbfb76-1fc6-48f7-b71d-91ac6298247b")
        self.version = os.getenv("CARTESIA_VERSION", "2026-03-01")
        self.client = httpx.AsyncClient(timeout=45)

    async def synthesize(self, text: str) -> TtsResult:
        if self.api_key:
            chunks: list[bytes] = []
            async with self.client.stream(
                "POST",
                "https://api.cartesia.ai/tts/bytes",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Cartesia-Version": self.version,
                    "Content-Type": "application/json",
                },
                json={
                    "model_id": self.model_id,
                    "transcript": text,
                    "voice": {"id": self.voice_id},
                    "output_format": {
                        "container": "wav",
                        "encoding": "pcm_s16le",
                        "sample_rate": 44100,
                    },
                    "language": "en",
                },
            ) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes():
                    if chunk:
                        chunks.append(chunk)
            return TtsResult(
                audio_bytes=b"".join(chunks),
                chunk_count=len(chunks),
                character_count=len(text),
                mime_type="audio/wav",
                metadata={"mode": "live", "format": "wav", "model": self.model_id, "voice_id": self.voice_id},
            )

        await asyncio.sleep(0.055)
        audio = _silent_wav()
        return TtsResult(
            audio_bytes=audio,
            chunk_count=1,
            character_count=len(text),
            mime_type="audio/wav",
            metadata={"mode": "mock" if not self.api_key else "configured", "format": "pcm_s16le"},
        )

    async def stream_synthesize(self, text: str):
        if not self.api_key:
            async for event in self._mock_stream_synthesize(text, "missing_api_key"):
                yield event
            return

        chunk_count = 0
        try:
            async with self.client.stream(
                "POST",
                "https://api.cartesia.ai/tts/bytes",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Cartesia-Version": self.version,
                    "Content-Type": "application/json",
                },
                json={
                    "model_id": self.model_id,
                    "transcript": text,
                    "voice": {"id": self.voice_id},
                    "output_format": {
                        "container": "wav",
                        "encoding": "pcm_s16le",
                        "sample_rate": 44100,
                    },
                    "language": "en",
                },
            ) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes():
                    if chunk:
                        chunk_count += 1
                        yield {"type": "audio", "audio": chunk, "mime_type": "audio/wav"}
        except httpx.HTTPError as exc:
            async for event in self._mock_stream_synthesize(text, f"cartesia_error:{type(exc).__name__}"):
                yield event
            return
        yield {
            "type": "complete",
            "chunk_count": chunk_count,
            "character_count": len(text),
            "metadata": {"mode": "live", "format": "wav", "model": self.model_id, "voice_id": self.voice_id},
        }

    async def _mock_stream_synthesize(self, text: str, reason: str):
        yield {
            "type": "audio",
            "audio": _silent_wav(duration_seconds=max(0.25, min(1.2, len(text) / 90))),
            "mime_type": "audio/wav",
        }
        yield {
            "type": "complete",
            "chunk_count": 1,
            "character_count": len(text),
            "metadata": {"mode": "mock", "reason": reason, "format": "wav"},
        }


def _silent_wav(duration_seconds: float = 0.4, sample_rate: int = 16000) -> bytes:
    buffer = io.BytesIO()
    frame_count = int(duration_seconds * sample_rate)
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"\x00\x00" * frame_count)
    return buffer.getvalue()
