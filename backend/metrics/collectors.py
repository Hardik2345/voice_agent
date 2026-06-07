from __future__ import annotations

from collections import defaultdict

from metrics.latency import summarize
from models.request import InteractionRecord


def collect_latency_summaries(records: list[InteractionRecord]) -> dict[str, dict[str, float]]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for record in records:
        grouped["stt"].append(record.latency_metrics.stt_ms)
        grouped["llm"].append(record.latency_metrics.llm_ms)
        grouped["tts"].append(record.latency_metrics.tts_ms)
        grouped["e2e"].append(record.latency_metrics.e2e_ms)
    return {name: summarize(values).model_dump() for name, values in grouped.items()}

