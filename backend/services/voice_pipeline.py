from __future__ import annotations

import base64
from datetime import datetime, timezone

from models.provider_usage import ProviderUsage
from models.request import InteractionRecord, VoiceRequest, VoiceResponse
from providers.llm.base import StreamingLlmProvider
from providers.stt.base import StreamingSttProvider
from providers.tts.base import StreamingTtsProvider
from repositories.requests_repo import save_interaction
from services.cost_service import calculate_request_costs
from services.latency_service import build_latency_metrics
from utils.ids import new_request_id
from utils.timer import measure_ms


class VoicePipeline:
    def __init__(
        self,
        stt_provider: StreamingSttProvider,
        llm_provider: StreamingLlmProvider,
        tts_provider: StreamingTtsProvider,
    ) -> None:
        self.stt_provider = stt_provider
        self.llm_provider = llm_provider
        self.tts_provider = tts_provider

    async def run(self, request: VoiceRequest) -> VoiceResponse:
        request_id = new_request_id()
        audio_bytes = base64.b64decode(request.audio_base64) if request.audio_base64 else None
        with measure_ms() as stt_timer:
            stt_result = await self.stt_provider.transcribe(
                request.audio_duration_seconds,
                request.transcript_hint,
                audio_bytes,
                request.audio_mime_type,
            )
        with measure_ms() as llm_timer:
            llm_result = await self.llm_provider.generate(stt_result.transcript)
        with measure_ms() as tts_timer:
            tts_result = await self.tts_provider.synthesize(llm_result.text)

        usage = ProviderUsage(
            audio_duration_seconds=request.audio_duration_seconds,
            input_tokens=llm_result.input_tokens,
            output_tokens=llm_result.output_tokens,
            tts_characters=tts_result.character_count,
        )
        latency = build_latency_metrics(stt_timer.elapsed_ms, llm_timer.elapsed_ms, tts_timer.elapsed_ms)
        costs = calculate_request_costs(
            usage,
            self.stt_provider.name,
            self.llm_provider.name,
            self.tts_provider.name,
        )
        metadata = {
            "stt": stt_result.metadata,
            "llm": llm_result.metadata,
            "tts": tts_result.metadata,
            "streaming": {
                "stt_partials": len(stt_result.partials),
                "llm_first_tokens": llm_result.first_tokens,
                "tts_chunks": tts_result.chunk_count,
            },
        }

        response = VoiceResponse(
            request_id=request_id,
            transcript=stt_result.transcript,
            response=llm_result.text,
            latency_metrics=latency,
            cost_metrics=costs,
            provider_metadata=metadata,
            audio_base64=base64.b64encode(tts_result.audio_bytes).decode("ascii") if tts_result.audio_bytes else None,
            audio_mime_type=tts_result.mime_type,
        )
        save_interaction(
            InteractionRecord(
                request_id=request_id,
                timestamp=datetime.now(timezone.utc),
                transcript=stt_result.transcript,
                response=llm_result.text,
                stt_provider=self.stt_provider.name,
                llm_provider=self.llm_provider.name,
                tts_provider=self.tts_provider.name,
                usage=usage,
                latency_metrics=latency,
                cost_metrics=costs,
                provider_metadata=metadata,
            )
        )
        return response
