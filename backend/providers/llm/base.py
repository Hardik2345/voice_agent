from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class LlmResult:
    text: str
    first_tokens: list[str]
    input_tokens: int
    output_tokens: int
    metadata: dict[str, str]


class StreamingLlmProvider(ABC):
    name: str

    @abstractmethod
    async def generate(self, transcript: str) -> LlmResult:
        raise NotImplementedError

