from __future__ import annotations

from benchmarking.pricing_registry import LLM_PRICING, STT_PRICING, TTS_PRICING
from models.cost import CostMetrics, ProviderCostSimulation
from models.provider_usage import ProviderUsage


def estimate_stt_cost(provider: str, audio_duration_seconds: float) -> float:
    pricing = STT_PRICING[provider]
    return (audio_duration_seconds / 60) * pricing.usd_per_minute


def estimate_llm_cost(provider: str, input_tokens: int, output_tokens: int) -> float:
    pricing = LLM_PRICING[provider]
    input_cost = input_tokens / 1_000_000 * pricing.usd_per_million_input_tokens
    output_cost = output_tokens / 1_000_000 * pricing.usd_per_million_output_tokens
    return input_cost + output_cost


def estimate_tts_cost(provider: str, characters: int) -> float:
    pricing = TTS_PRICING[provider]
    return characters / 1_000_000 * pricing.usd_per_million_characters


def estimate_costs(usage: ProviderUsage, stt_provider: str, llm_provider: str, tts_provider: str) -> CostMetrics:
    stt = estimate_stt_cost(stt_provider, usage.audio_duration_seconds)
    llm = estimate_llm_cost(llm_provider, usage.input_tokens, usage.output_tokens)
    tts = estimate_tts_cost(tts_provider, usage.tts_characters)
    return CostMetrics(stt_usd=stt, llm_usd=llm, tts_usd=tts, total_usd=stt + llm + tts)


def simulate_provider_costs(usage: ProviderUsage) -> ProviderCostSimulation:
    stt = {name: estimate_stt_cost(name, usage.audio_duration_seconds) for name in STT_PRICING}
    llm = {name: estimate_llm_cost(name, usage.input_tokens, usage.output_tokens) for name in LLM_PRICING}
    tts = {name: estimate_tts_cost(name, usage.tts_characters) for name in TTS_PRICING}
    bundles = {
        f"{stt_name}+{llm_name}+{tts_name}": stt_cost + llm_cost + tts_cost
        for stt_name, stt_cost in stt.items()
        for llm_name, llm_cost in llm.items()
        for tts_name, tts_cost in tts.items()
    }
    return ProviderCostSimulation(stt=stt, llm=llm, tts=tts, bundles=bundles)

