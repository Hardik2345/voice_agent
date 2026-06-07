from __future__ import annotations

from repositories.requests_repo import list_interactions


def load_recent_metric_records(
    limit: int = 500,
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
):
    return list_interactions(
        limit=limit,
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
