from __future__ import annotations

from models.metrics import LatencyMetrics


def build_latency_metrics(stt_ms: float, llm_ms: float, tts_ms: float) -> LatencyMetrics:
    return LatencyMetrics(
        stt_ms=stt_ms,
        llm_ms=llm_ms,
        tts_ms=tts_ms,
        e2e_ms=stt_ms + llm_ms + tts_ms,
    )

