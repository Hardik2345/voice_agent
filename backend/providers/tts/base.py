from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class TtsResult:
    audio_bytes: bytes
    chunk_count: int
    character_count: int
    mime_type: str
    metadata: dict[str, str]


class StreamingTtsProvider(ABC):
    name: str

    @abstractmethod
    async def synthesize(self, text: str) -> TtsResult:
        raise NotImplementedError
