from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SttPricing:
    provider: str
    usd_per_minute: float


@dataclass(frozen=True)
class LlmPricing:
    provider: str
    usd_per_million_input_tokens: float
    usd_per_million_output_tokens: float


@dataclass(frozen=True)
class TtsPricing:
    provider: str
    usd_per_million_characters: float


STT_PRICING = {
    "deepgram": SttPricing("deepgram", usd_per_minute=0.0043),
    "assemblyai": SttPricing("assemblyai", usd_per_minute=0.0060),
    "whisper_api": SttPricing("whisper_api", usd_per_minute=0.0060),
}

LLM_PRICING = {
    "gpt4o_mini": LlmPricing("gpt4o_mini", 0.15, 0.60),
    "gemini_flash": LlmPricing("gemini_flash", 0.35, 1.05),
    "claude_haiku": LlmPricing("claude_haiku", 0.80, 4.00),
}

TTS_PRICING = {
    "cartesia": TtsPricing("cartesia", usd_per_million_characters=30.0),
    "elevenlabs": TtsPricing("elevenlabs", usd_per_million_characters=165.0),
}

