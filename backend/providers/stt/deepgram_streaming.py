from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator
from urllib.parse import urlencode

import httpx
import websockets


class DeepgramStreamingSttProvider:
    name = "deepgram"

    def __init__(self) -> None:
        self.api_key = os.getenv("DEEPGRAM_API_KEY")
        self.model = os.getenv("DEEPGRAM_MODEL", "nova-3")
        self.client = httpx.AsyncClient(timeout=30)

    async def stream_transcripts(
        self,
        audio_chunks: AsyncIterator[bytes],
        mime_type: str | None = None,
    ) -> AsyncIterator[dict]:
        if not self.api_key:
            async for _ in audio_chunks:
                pass
            text = "What is the fastest way to reduce latency in a streaming voice agent?"
            yield {"type": "partial", "text": text[:34], "metadata": {"mode": "mock"}}
            await asyncio.sleep(0.05)
            yield {"type": "final", "text": text, "metadata": {"mode": "mock"}}
            return

        params_dict = {
            "model": self.model,
            "smart_format": "true",
            "interim_results": "true",
            "endpointing": "300",
            "vad_events": "true",
        }
        params = urlencode(params_dict)
        url = f"wss://api.deepgram.com/v1/listen?{params}"
        queue: asyncio.Queue[dict | None] = asyncio.Queue()
        last_transcript = ""
        last_metadata: dict = {"mode": "live", "model": self.model, "mime_type": mime_type or "unknown"}
        sent_chunks: list[bytes] = []

        try:
            async with websockets.connect(
                url,
                extra_headers={"Authorization": f"Token {self.api_key}"},
                ping_interval=10,
                ping_timeout=20,
            ) as socket:
                sender = asyncio.create_task(self._send_audio(socket, audio_chunks, sent_chunks))
                receiver = asyncio.create_task(self._receive_transcripts(socket, queue, mime_type))
                try:
                    while True:
                        try:
                            event = await asyncio.wait_for(queue.get(), timeout=1.0)
                        except asyncio.TimeoutError:
                            if sender.done():
                                if last_transcript:
                                    yield {
                                        "type": "final",
                                        "text": last_transcript,
                                        "metadata": {**last_metadata, "final_reason": "post_stop_timeout"},
                                    }
                                else:
                                    transcript = await self._transcribe_prerecorded_fallback(sent_chunks, mime_type)
                                    if transcript:
                                        yield {
                                            "type": "final",
                                            "text": transcript,
                                            "metadata": {
                                                "mode": "live_prerecorded_fallback",
                                                "model": self.model,
                                                "mime_type": mime_type or "unknown",
                                            },
                                        }
                                break
                            continue
                        if event is None:
                            if last_transcript:
                                yield {
                                    "type": "final",
                                    "text": last_transcript,
                                    "metadata": {**last_metadata, "final_reason": "socket_closed"},
                                }
                            break
                        if event.get("text"):
                            last_transcript = event["text"]
                            last_metadata = event.get("metadata", last_metadata)
                        yield event
                finally:
                    sender.cancel()
                    receiver.cancel()
        except Exception:
            async for _ in audio_chunks:
                pass
            transcript = await self._transcribe_prerecorded_fallback(sent_chunks, mime_type)
            if transcript:
                yield {
                    "type": "final",
                    "text": transcript,
                    "metadata": {
                        "mode": "live_prerecorded_fallback",
                        "reason": "deepgram_stream_error",
                        "model": self.model,
                        "mime_type": mime_type or "unknown",
                    },
                }
                return
            text = "What is the fastest way to reduce latency in a streaming voice agent?"
            yield {"type": "partial", "text": text[:34], "metadata": {"mode": "mock", "reason": "deepgram_stream_error"}}
            yield {"type": "final", "text": text, "metadata": {"mode": "mock", "reason": "deepgram_stream_error"}}

    async def _send_audio(self, socket, audio_chunks: AsyncIterator[bytes], sent_chunks: list[bytes]) -> None:
        async for chunk in audio_chunks:
            sent_chunks.append(chunk)
            await socket.send(chunk)
        await socket.send(json.dumps({"type": "CloseStream"}))

    async def _receive_transcripts(
        self,
        socket,
        queue: asyncio.Queue[dict | None],
        mime_type: str | None,
    ) -> None:
        async for message in socket:
            payload = json.loads(message)
            channel = payload.get("channel") or {}
            alternatives = channel.get("alternatives") or []
            transcript = alternatives[0].get("transcript", "") if alternatives else ""
            if not transcript:
                continue
            is_final = bool(payload.get("is_final") or payload.get("speech_final"))
            await queue.put(
                {
                    "type": "final" if is_final else "partial",
                    "text": transcript,
                    "metadata": {
                        "mode": "live",
                        "model": self.model,
                        "mime_type": mime_type or "unknown",
                    },
                }
            )
            if payload.get("speech_final"):
                await queue.put(None)
                return
        await queue.put(None)

    async def _transcribe_prerecorded_fallback(self, chunks: list[bytes], mime_type: str | None) -> str:
        if not chunks:
            return ""
        try:
            response = await self.client.post(
                "https://api.deepgram.com/v1/listen",
                params={"model": self.model, "smart_format": "true"},
                headers={
                    "Authorization": f"Token {self.api_key}",
                    "Content-Type": mime_type or "application/octet-stream",
                },
                content=b"".join(chunks),
            )
            response.raise_for_status()
            payload = response.json()
            return (
                payload.get("results", {})
                .get("channels", [{}])[0]
                .get("alternatives", [{}])[0]
                .get("transcript", "")
            )
        except httpx.HTTPError:
            return ""
