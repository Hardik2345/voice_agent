from __future__ import annotations

import asyncio
import os

import httpx

from providers.stt.base import StreamingSttProvider, SttResult


class DeepgramSttProvider(StreamingSttProvider):
    name = "deepgram"

    def __init__(self) -> None:
        self.api_key = os.getenv("DEEPGRAM_API_KEY")
        self.model = os.getenv("DEEPGRAM_MODEL", "nova-3")
        self.client = httpx.AsyncClient(timeout=30)

    async def transcribe(
        self,
        audio_duration_seconds: float,
        transcript_hint: str | None = None,
        audio_bytes: bytes | None = None,
        audio_mime_type: str | None = None,
    ) -> SttResult:
        if self.api_key and audio_bytes:
            response = await self.client.post(
                "https://api.deepgram.com/v1/listen",
                params={"model": self.model, "smart_format": "true"},
                headers={
                    "Authorization": f"Token {self.api_key}",
                    "Content-Type": audio_mime_type or "application/octet-stream",
                },
                content=audio_bytes,
            )
            response.raise_for_status()
            payload = response.json()
            transcript = (
                payload.get("results", {})
                .get("channels", [{}])[0]
                .get("alternatives", [{}])[0]
                .get("transcript", "")
            )
            return SttResult(
                transcript=transcript or transcript_hint or "",
                partials=[transcript] if transcript else [],
                metadata={"mode": "live", "model": self.model, "mime_type": audio_mime_type or "unknown"},
            )

        await asyncio.sleep(0.045)
        transcript = transcript_hint or "What is the fastest way to reduce latency in a streaming voice agent?"
        return SttResult(
            transcript=transcript,
            partials=[transcript[:24], transcript],
            metadata={
                "mode": "mock",
                "reason": "missing_api_key_or_audio",
                "configured": str(bool(self.api_key)).lower(),
            },
        )
