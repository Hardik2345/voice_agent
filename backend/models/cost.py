from __future__ import annotations

from pydantic import BaseModel, Field


class CostMetrics(BaseModel):
    stt_usd: float = Field(ge=0)
    llm_usd: float = Field(ge=0)
    tts_usd: float = Field(ge=0)
    total_usd: float = Field(ge=0)


class ProviderCostSimulation(BaseModel):
    stt: dict[str, float]
    llm: dict[str, float]
    tts: dict[str, float]
    bundles: dict[str, float]

