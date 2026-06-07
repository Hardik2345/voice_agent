from __future__ import annotations

import asyncio
import base64
import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import datetime, timezone
from time import perf_counter

from fastapi import WebSocket

from models.cost import CostMetrics
from models.metrics import LatencyMetrics
from models.provider_usage import ProviderUsage
from models.request import InteractionRecord
from providers.llm.openai_provider import OpenAiLlmProvider
from providers.stt.deepgram_streaming import DeepgramStreamingSttProvider
from providers.tts.cartesia import CartesiaTtsProvider
from repositories.requests_repo import save_interaction
from services.cost_service import calculate_request_costs
from utils.ids import new_request_id

logger = logging.getLogger(__name__)


@dataclass
class StreamingTurnState:
    request_id: str
    speech_start: float
    user_stopped_speaking_ms: float | None = None
    stt_first_partial_ms: float | None = None
    stt_final_ms: float | None = None
    llm_first_token_ms: float | None = None
    llm_complete_ms: float | None = None
    tts_first_audio_byte_ms: float | None = None
    tts_complete_ms: float | None = None
    e2e_first_audio_byte_ms: float | None = None


class StreamingVoicePipeline:
    def __init__(
        self,
        stt_provider: DeepgramStreamingSttProvider,
        llm_provider: OpenAiLlmProvider,
        tts_provider: CartesiaTtsProvider,
    ) -> None:
        self.stt_provider = stt_provider
        self.llm_provider = llm_provider
        self.tts_provider = tts_provider

    async def run(self, websocket: WebSocket) -> None:
        await websocket.accept()
        start_message = await websocket.receive_json()
        if start_message.get("type") != "start":
            await websocket.send_json({"type": "error", "message": "Expected start event"})
            await websocket.close()
            return

        request_id = new_request_id()
        state = StreamingTurnState(request_id=request_id, speech_start=perf_counter())
        mime_type = start_message.get("mime_type")
        audio_queue: asyncio.Queue[bytes | None] = asyncio.Queue()
        receiver = asyncio.create_task(self._receive_audio(websocket, audio_queue, state))
        transcript = ""
        stt_metadata: dict = {}

        try:
            await websocket.send_json({"type": "status", "message": "stream_started"})
            async for stt_event in self.stt_provider.stream_transcripts(self._audio_iterator(audio_queue), mime_type):
                now_ms = self._elapsed_ms(state)
                if stt_event["type"] == "partial":
                    if state.stt_first_partial_ms is None:
                        state.stt_first_partial_ms = now_ms
                    await websocket.send_json({"type": "stt_partial", "text": stt_event["text"]})
                elif stt_event["type"] == "final":
                    transcript = stt_event["text"]
                    stt_metadata = stt_event.get("metadata", {})
                    state.stt_final_ms = now_ms
                    logger.info("streaming STT final request_id=%s transcript=%s", request_id, transcript)
                    await websocket.send_json({"type": "stt_final", "text": transcript})
                    break

            if not transcript:
                transcript = "What is the fastest way to reduce latency in a streaming voice agent?"
                state.stt_final_ms = self._elapsed_ms(state)
                stt_metadata = {"mode": "mock", "reason": "empty_stream_transcript"}
                logger.info("streaming STT empty fallback request_id=%s", request_id)
                await websocket.send_json({"type": "stt_final", "text": transcript})

            await websocket.send_json({"type": "status", "message": "llm_started"})
            response_text, usage, llm_metadata = await self._stream_llm_and_tts(websocket, transcript, state)
            latency = LatencyMetrics(
                stt_ms=state.stt_final_ms or 0,
                llm_ms=(state.llm_complete_ms or 0) - (state.stt_final_ms or 0),
                tts_ms=(state.tts_complete_ms or 0) - (state.llm_first_token_ms or state.stt_final_ms or 0),
                e2e_ms=state.tts_complete_ms or 0,
            )
            costs = calculate_request_costs(
                usage,
                self.stt_provider.name,
                self.llm_provider.name,
                self.tts_provider.name,
            )
            metadata = {
                "stt": stt_metadata,
                "llm": llm_metadata,
                "tts": {"mode": "live" if self.tts_provider.api_key else "mock"},
                "streaming_latency": {
                    "user_stopped_speaking_ms": state.user_stopped_speaking_ms,
                    "stt_first_partial_ms": state.stt_first_partial_ms,
                    "stt_final_ms": state.stt_final_ms,
                    "llm_first_token_ms": state.llm_first_token_ms,
                    "llm_complete_ms": state.llm_complete_ms,
                    "tts_first_audio_byte_ms": state.tts_first_audio_byte_ms,
                    "tts_complete_ms": state.tts_complete_ms,
                    "e2e_first_audio_byte_ms": state.e2e_first_audio_byte_ms,
                },
            }
            save_interaction(
                InteractionRecord(
                    request_id=request_id,
                    timestamp=datetime.now(timezone.utc),
                    transcript=transcript,
                    response=response_text,
                    stt_provider=self.stt_provider.name,
                    llm_provider=self.llm_provider.name,
                    tts_provider=self.tts_provider.name,
                    usage=usage,
                    latency_metrics=latency,
                    cost_metrics=costs,
                    provider_metadata=metadata,
                )
            )
            await websocket.send_json(
                {
                    "type": "metrics",
                    "request_id": request_id,
                    "latency": latency.model_dump(),
                    "cost": costs.model_dump(),
                    "streaming_latency": metadata["streaming_latency"],
                }
            )
        except Exception as exc:
            logger.exception("streaming voice pipeline failed request_id=%s", request_id)
            try:
                await websocket.send_json({"type": "error", "message": type(exc).__name__})
            except Exception:
                pass
        finally:
            receiver.cancel()

    async def _receive_audio(
        self,
        websocket: WebSocket,
        audio_queue: asyncio.Queue[bytes | None],
        state: StreamingTurnState,
    ) -> None:
        while True:
            message = await websocket.receive_json()
            if message.get("type") == "audio_chunk":
                await audio_queue.put(base64.b64decode(message["audio_base64"]))
            elif message.get("type") == "stop":
                state.user_stopped_speaking_ms = self._elapsed_ms(state)
                logger.info("streaming stop received")
                await audio_queue.put(None)
                return

    async def _audio_iterator(self, audio_queue: asyncio.Queue[bytes | None]) -> AsyncIterator[bytes]:
        while True:
            chunk = await audio_queue.get()
            if chunk is None:
                return
            yield chunk

    async def _stream_llm_and_tts(
        self,
        websocket: WebSocket,
        transcript: str,
        state: StreamingTurnState,
    ) -> tuple[str, ProviderUsage, dict]:
        response_parts: list[str] = []
        speak_buffer = ""
        input_tokens = max(1, len(transcript.split()) + 12)
        output_tokens = 0
        first_tokens: list[str] = []
        llm_metadata: dict = {}
        tts_characters = 0

        async for event in self.llm_provider.stream_generate(transcript):
            if event["type"] == "delta":
                if state.llm_first_token_ms is None:
                    state.llm_first_token_ms = self._elapsed_ms(state)
                delta = event["text"]
                response_parts.append(delta)
                speak_buffer += delta
                await websocket.send_json({"type": "llm_delta", "text": delta})
                if self._should_flush_speech(speak_buffer):
                    tts_characters += await self._stream_tts(websocket, speak_buffer.strip(), state)
                    speak_buffer = ""
            elif event["type"] == "complete":
                state.llm_complete_ms = self._elapsed_ms(state)
                input_tokens = event["input_tokens"]
                output_tokens = event["output_tokens"]
                first_tokens = event["first_tokens"]
                llm_metadata = event["metadata"]

        if speak_buffer.strip():
            tts_characters += await self._stream_tts(websocket, speak_buffer.strip(), state)
        state.tts_complete_ms = self._elapsed_ms(state)

        return (
            "".join(response_parts).strip(),
            ProviderUsage(
                audio_duration_seconds=(state.stt_final_ms or self._elapsed_ms(state)) / 1000,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                tts_characters=tts_characters,
            ),
            {**llm_metadata, "first_tokens": first_tokens},
        )

    async def _stream_tts(self, websocket: WebSocket, text: str, state: StreamingTurnState) -> int:
        if not text or not any(character.isalnum() for character in text):
            return 0
        await websocket.send_json({"type": "tts_start", "text": text})
        async for event in self.tts_provider.stream_synthesize(text):
            if event["type"] == "audio":
                now_ms = self._elapsed_ms(state)
                if state.tts_first_audio_byte_ms is None:
                    state.tts_first_audio_byte_ms = now_ms
                    state.e2e_first_audio_byte_ms = now_ms
                await websocket.send_json(
                    {
                        "type": "audio_chunk",
                        "audio_base64": base64.b64encode(event["audio"]).decode("ascii"),
                        "mime_type": event["mime_type"],
                    }
                )
        await websocket.send_json({"type": "tts_end"})
        return len(text)

    def _should_flush_speech(self, text: str) -> bool:
        stripped = text.strip()
        return len(stripped) >= 120 or stripped.endswith((".", "!", "?", "\n"))

    def _elapsed_ms(self, state: StreamingTurnState) -> float:
        return (perf_counter() - state.speech_start) * 1000
