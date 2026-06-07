from __future__ import annotations

import json
from datetime import datetime

from database.sqlite import connect
from models.cost import CostMetrics
from models.metrics import LatencyMetrics
from models.provider_usage import ProviderUsage
from models.request import InteractionRecord


def save_interaction(record: InteractionRecord) -> None:
    with connect() as db:
        db.execute(
            """
            INSERT OR REPLACE INTO interactions (
                request_id, timestamp, transcript, response, stt_provider, llm_provider, tts_provider,
                audio_duration_seconds, input_tokens, output_tokens, tts_characters,
                stt_latency_ms, llm_latency_ms, tts_latency_ms, e2e_latency_ms,
                stt_cost_usd, llm_cost_usd, tts_cost_usd, total_cost_usd,
                provider_metadata_json, success
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.request_id,
                record.timestamp.isoformat(),
                record.transcript,
                record.response,
                record.stt_provider,
                record.llm_provider,
                record.tts_provider,
                record.usage.audio_duration_seconds,
                record.usage.input_tokens,
                record.usage.output_tokens,
                record.usage.tts_characters,
                record.latency_metrics.stt_ms,
                record.latency_metrics.llm_ms,
                record.latency_metrics.tts_ms,
                record.latency_metrics.e2e_ms,
                record.cost_metrics.stt_usd,
                record.cost_metrics.llm_usd,
                record.cost_metrics.tts_usd,
                record.cost_metrics.total_usd,
                json.dumps(record.provider_metadata),
                1 if record.success else 0,
            ),
        )
        db.commit()


def list_interactions(
    limit: int = 100,
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> list[InteractionRecord]:
    filters = []
    values: list[str | int] = []
    if stt_provider:
        filters.append("stt_provider = ?")
        values.append(stt_provider)
    if llm_provider:
        filters.append("llm_provider = ?")
        values.append(llm_provider)
    if tts_provider:
        filters.append("tts_provider = ?")
        values.append(tts_provider)

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    values.append(limit)
    with connect() as db:
        rows = db.execute(
            f"SELECT * FROM interactions {where_clause} ORDER BY timestamp DESC LIMIT ?",
            values,
        ).fetchall()
    return [_row_to_record(row) for row in rows]


def _row_to_record(row) -> InteractionRecord:
    return InteractionRecord(
        request_id=row["request_id"],
        timestamp=datetime.fromisoformat(row["timestamp"]),
        transcript=row["transcript"],
        response=row["response"],
        stt_provider=row["stt_provider"],
        llm_provider=row["llm_provider"],
        tts_provider=row["tts_provider"],
        usage=ProviderUsage(
            audio_duration_seconds=row["audio_duration_seconds"],
            input_tokens=row["input_tokens"],
            output_tokens=row["output_tokens"],
            tts_characters=row["tts_characters"],
        ),
        latency_metrics=LatencyMetrics(
            stt_ms=row["stt_latency_ms"],
            llm_ms=row["llm_latency_ms"],
            tts_ms=row["tts_latency_ms"],
            e2e_ms=row["e2e_latency_ms"],
        ),
        cost_metrics=CostMetrics(
            stt_usd=row["stt_cost_usd"],
            llm_usd=row["llm_cost_usd"],
            tts_usd=row["tts_cost_usd"],
            total_usd=row["total_cost_usd"],
        ),
        provider_metadata=json.loads(row["provider_metadata_json"]),
        success=bool(row["success"]),
    )
