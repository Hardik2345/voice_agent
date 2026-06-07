from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from models.cost import CostMetrics
from models.metrics import LatencyMetrics
from models.provider_usage import ProviderUsage


class VoiceRequest(BaseModel):
    audio_duration_seconds: float = Field(default=3.0, ge=0)
    transcript_hint: str | None = None
    audio_base64: str | None = None
    audio_mime_type: str | None = None


class VoiceResponse(BaseModel):
    request_id: str
    transcript: str
    response: str
    latency_metrics: LatencyMetrics
    cost_metrics: CostMetrics
    provider_metadata: dict[str, Any]
    audio_base64: str | None = None
    audio_mime_type: str | None = None


class InteractionRecord(BaseModel):
    request_id: str
    timestamp: datetime
    transcript: str
    response: str
    stt_provider: str
    llm_provider: str
    tts_provider: str
    usage: ProviderUsage
    latency_metrics: LatencyMetrics
    cost_metrics: CostMetrics
    provider_metadata: dict[str, Any]
    success: bool = True
