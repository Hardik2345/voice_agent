from __future__ import annotations

from fastapi import APIRouter

from benchmarking.provider_registry import available_providers
from models.provider_usage import ProviderUsage
from repositories.requests_repo import list_interactions
from services.analytics_service import overview
from services.cost_service import simulate_costs

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview")
async def get_overview(
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> dict:
    return overview(stt_provider=stt_provider, llm_provider=llm_provider, tts_provider=tts_provider)


@router.get("/requests")
async def get_requests(
    limit: int = 50,
    stt_provider: str | None = None,
    llm_provider: str | None = None,
    tts_provider: str | None = None,
) -> list[dict]:
    return [
        record.model_dump(mode="json")
        for record in list_interactions(
            limit=limit,
            stt_provider=stt_provider,
            llm_provider=llm_provider,
            tts_provider=tts_provider,
        )
    ]


@router.get("/providers")
async def get_providers() -> dict:
    return available_providers()


@router.post("/simulate-costs")
async def simulate_provider_costs(usage: ProviderUsage) -> dict:
    return simulate_costs(usage).model_dump()
