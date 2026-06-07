from __future__ import annotations

from benchmarking.pricing_registry import LLM_PRICING, STT_PRICING, TTS_PRICING


def available_providers() -> dict[str, list[str]]:
    return {
        "stt": sorted(STT_PRICING),
        "llm": sorted(LLM_PRICING),
        "tts": sorted(TTS_PRICING),
    }

