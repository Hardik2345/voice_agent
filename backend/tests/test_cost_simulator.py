from __future__ import annotations

from benchmarking.cost_simulator import simulate_provider_costs
from models.provider_usage import ProviderUsage


def test_cost_simulator_returns_all_provider_groups() -> None:
    usage = ProviderUsage(
        audio_duration_seconds=60,
        input_tokens=1000,
        output_tokens=500,
        tts_characters=2000,
    )
    simulation = simulate_provider_costs(usage)
    assert "deepgram" in simulation.stt
    assert "gpt4o_mini" in simulation.llm
    assert "cartesia" in simulation.tts
    assert simulation.bundles

