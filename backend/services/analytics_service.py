from __future__ import annotations

from metrics.collectors import collect_latency_summaries
from models.provider_usage import ProviderUsage
from repositories.requests_repo import list_interactions
from services.cost_service import calculate_request_costs, simulate_costs


def overview(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> dict:
    records = list_interactions(
        limit=1000,
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
    total = len(records)
    successes = sum(1 for record in records if record.success)
    total_cost = sum(record.cost_metrics.total_usd for record in records)
    e2e = [record.latency_metrics.e2e_ms for record in records]
    avg_latency = sum(e2e) / len(e2e) if e2e else 0
    p95_latency = collect_latency_summaries(records).get("e2e", {}).get("p95_ms", 0)
    streaming_metrics = [_streaming_latency(record.provider_metadata) for record in records]
    user_stopped_speaking_values = _metric_values(streaming_metrics, "user_stopped_speaking_ms")
    first_audio_values = _metric_values(streaming_metrics, "e2e_first_audio_byte_ms")
    stt_final_values = _metric_values(streaming_metrics, "stt_final_ms")
    llm_first_token_values = _metric_values(streaming_metrics, "llm_first_token_ms")
    tts_first_audio_values = _metric_values(streaming_metrics, "tts_first_audio_byte_ms")
    first_audio_after_stop_values = _after_user_stop_values(streaming_metrics, "e2e_first_audio_byte_ms")
    stt_final_after_stop_values = _after_user_stop_values(streaming_metrics, "stt_final_ms")
    llm_first_token_after_stop_values = _after_user_stop_values(streaming_metrics, "llm_first_token_ms")
    tts_first_audio_after_stop_values = _after_user_stop_values(streaming_metrics, "tts_first_audio_byte_ms")
    completion_after_stop_values = _after_user_stop_values(streaming_metrics, "tts_complete_ms")
    stt_stage_after_stop_values = _stage_after_user_stop_values(streaming_metrics, "user_stopped_speaking_ms", "stt_final_ms")
    llm_stage_after_stop_values = _stage_after_user_stop_values(streaming_metrics, "stt_final_ms", "llm_complete_ms")
    tts_stage_after_stop_values = _stage_after_user_stop_values(streaming_metrics, "llm_complete_ms", "tts_complete_ms")
    return {
        "total_requests": total,
        "success_rate": successes / total if total else 0,
        "average_latency_ms": avg_latency,
        "p95_latency_ms": p95_latency,
        "average_first_audio_ms": _average(first_audio_values),
        "p95_first_audio_ms": _p95(first_audio_values),
        "average_stt_final_ms": _average(stt_final_values),
        "average_llm_first_token_ms": _average(llm_first_token_values),
        "average_tts_first_audio_byte_ms": _average(tts_first_audio_values),
        "average_user_stopped_speaking_ms": _average(user_stopped_speaking_values),
        "p95_user_stopped_speaking_ms": _p95(user_stopped_speaking_values),
        "average_first_audio_after_user_stop_ms": _average(first_audio_after_stop_values),
        "p95_first_audio_after_user_stop_ms": _p95(first_audio_after_stop_values),
        "average_stt_final_after_user_stop_ms": _average(stt_final_after_stop_values),
        "average_llm_first_token_after_user_stop_ms": _average(llm_first_token_after_stop_values),
        "average_tts_first_audio_byte_after_user_stop_ms": _average(tts_first_audio_after_stop_values),
        "average_completion_after_user_stop_ms": _average(completion_after_stop_values),
        "p95_completion_after_user_stop_ms": _p95(completion_after_stop_values),
        "average_stt_stage_after_user_stop_ms": _average(stt_stage_after_stop_values),
        "average_llm_stage_after_user_stop_ms": _average(llm_stage_after_stop_values),
        "average_tts_stage_after_user_stop_ms": _average(tts_stage_after_stop_values),
        "average_cost_usd": total_cost / total if total else 0,
        "total_cost_usd": total_cost,
    }


def _streaming_latency(metadata: dict) -> dict:
    value = metadata.get("streaming_latency")
    return value if isinstance(value, dict) else {}


def _metric_values(metrics: list[dict], key: str) -> list[float]:
    return [float(metric[key]) for metric in metrics if metric.get(key) is not None]


def _after_user_stop_values(metrics: list[dict], key: str) -> list[float]:
    values = []
    for metric in metrics:
        user_stop = metric.get("user_stopped_speaking_ms")
        value = metric.get(key)
        if user_stop is None or value is None:
            continue
        values.append(max(0, float(value) - float(user_stop)))
    return values


def _stage_after_user_stop_values(metrics: list[dict], start_key: str, end_key: str) -> list[float]:
    values = []
    for metric in metrics:
        start = metric.get(start_key)
        end = metric.get(end_key)
        if start is None or end is None:
            continue
        values.append(max(0, float(end) - float(start)))
    return values


def _average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0


def _p95(values: list[float]) -> float:
    if not values:
        return 0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round((len(ordered) - 1) * 0.95)))
    return ordered[index]


def latency_dashboard(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> dict:
    records = list_interactions(
        limit=1000,
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
    return {
        "summaries": collect_latency_summaries(records),
        "series": [
            {
                "request_id": record.request_id,
                "timestamp": record.timestamp.isoformat(),
                "stt_ms": record.latency_metrics.stt_ms,
                "llm_ms": record.latency_metrics.llm_ms,
                "tts_ms": record.latency_metrics.tts_ms,
                "e2e_ms": record.latency_metrics.e2e_ms,
            }
            for record in reversed(records)
        ],
    }


def cost_dashboard(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
    simulate_stt_provider: str = "deepgram",
    simulate_llm_provider: str = "gpt4o_mini",
    simulate_tts_provider: str = "cartesia",
    include_all_simulations: bool = False,
) -> dict:
    records = list_interactions(
        limit=1000,
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
    usage = ProviderUsage(
        audio_duration_seconds=sum(record.usage.audio_duration_seconds for record in records),
        input_tokens=sum(record.usage.input_tokens for record in records),
        output_tokens=sum(record.usage.output_tokens for record in records),
        tts_characters=sum(record.usage.tts_characters for record in records),
    )
    selected_cost = calculate_request_costs(
        usage,
        simulate_stt_provider,
        simulate_llm_provider,
        simulate_tts_provider,
    )
    return {
        "actual_total_usd": sum(record.cost_metrics.total_usd for record in records),
        "by_request": [
            {
                "request_id": record.request_id,
                "timestamp": record.timestamp.isoformat(),
                "stt_usd": record.cost_metrics.stt_usd,
                "llm_usd": record.cost_metrics.llm_usd,
                "tts_usd": record.cost_metrics.tts_usd,
                "total_usd": record.cost_metrics.total_usd,
            }
            for record in records
        ],
        "selected_simulation": {
            "stt_provider": simulate_stt_provider,
            "llm_provider": simulate_llm_provider,
            "tts_provider": simulate_tts_provider,
            "cost": selected_cost.total_usd,
        },
        "simulation": simulate_costs(usage).model_dump() if include_all_simulations else {
            "stt": {},
            "llm": {},
            "tts": {},
            "bundles": {},
        },
    }
