from __future__ import annotations

from pydantic import BaseModel, Field


class ProviderUsage(BaseModel):
    audio_duration_seconds: float = Field(ge=0)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    tts_characters: int = Field(ge=0)

