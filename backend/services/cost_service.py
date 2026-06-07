from __future__ import annotations

from benchmarking.cost_simulator import estimate_costs, simulate_provider_costs
from models.cost import CostMetrics, ProviderCostSimulation
from models.provider_usage import ProviderUsage


def calculate_request_costs(
    usage: ProviderUsage,
    stt_provider: str,
    llm_provider: str,
    tts_provider: str,
) -> CostMetrics:
    return estimate_costs(usage, stt_provider, llm_provider, tts_provider)


def simulate_costs(usage: ProviderUsage) -> ProviderCostSimulation:
    return simulate_provider_costs(usage)

