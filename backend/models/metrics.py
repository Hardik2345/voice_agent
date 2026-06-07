from __future__ import annotations

from pydantic import BaseModel, Field


class LatencyMetrics(BaseModel):
    stt_ms: float = Field(ge=0)
    llm_ms: float = Field(ge=0)
    tts_ms: float = Field(ge=0)
    e2e_ms: float = Field(ge=0)


class LatencySummary(BaseModel):
    avg_ms: float
    max_ms: float
    p50_ms: float
    p95_ms: float
    p99_ms: float

