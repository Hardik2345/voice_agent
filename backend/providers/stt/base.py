from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class SttResult:
    transcript: str
    partials: list[str]
    metadata: dict[str, str]


class StreamingSttProvider(ABC):
    name: str

    @abstractmethod
    async def transcribe(
        self,
        audio_duration_seconds: float,
        transcript_hint: str | None = None,
        audio_bytes: bytes | None = None,
        audio_mime_type: str | None = None,
    ) -> SttResult:
        raise NotImplementedError
