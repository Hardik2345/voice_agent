from __future__ import annotations

from fastapi import APIRouter

from services.analytics_service import cost_dashboard, latency_dashboard

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/latency")
async def get_latency_metrics(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> dict:
    return latency_dashboard(stt_provider=stt_provider, llm_provider=llm_provider, tts_provider=tts_provider)


@router.get("/costs")
async def get_cost_metrics(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
    simulate_stt_provider: str = "deepgram",
    simulate_llm_provider: str = "gpt4o_mini",
    simulate_tts_provider: str = "cartesia",
    include_all_simulations: bool = False,
) -> dict:
    return cost_dashboard(
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
        simulate_stt_provider=simulate_stt_provider,
        simulate_llm_provider=simulate_llm_provider,
        simulate_tts_provider=simulate_tts_provider,
        include_all_simulations=include_all_simulations,
    )
