from __future__ import annotations

import asyncio
import json
import os

import httpx

from providers.llm.base import LlmResult, StreamingLlmProvider


class OpenAiLlmProvider(StreamingLlmProvider):
    name = "gpt4o_mini"

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = httpx.AsyncClient(timeout=45)

    async def generate(self, transcript: str) -> LlmResult:
        if self.api_key:
            output_parts: list[str] = []
            first_tokens: list[str] = []
            input_tokens = max(1, len(transcript.split()) + 12)
            output_tokens = 0
            async with self.client.stream(
                "POST",
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a concise voice assistant. Reply in one or two short sentences.",
                        },
                        {"role": "user", "content": transcript},
                    ],
                    "stream": True,
                    "stream_options": {"include_usage": True},
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line.removeprefix("data: ").strip()
                    if data == "[DONE]":
                        break
                    event = json.loads(data)
                    choice = (event.get("choices") or [{}])[0]
                    delta = (choice.get("delta") or {}).get("content", "")
                    if delta:
                        output_parts.append(delta)
                        if len(first_tokens) < 6:
                            first_tokens.extend(delta.split()[: 6 - len(first_tokens)])
                    usage = event.get("usage") or {}
                    if usage:
                        input_tokens = usage.get("input_tokens") or input_tokens
                        input_tokens = usage.get("prompt_tokens") or input_tokens
                        output_tokens = usage.get("output_tokens") or output_tokens
                        output_tokens = usage.get("completion_tokens") or output_tokens

            text = "".join(output_parts).strip()
            if not output_tokens:
                output_tokens = max(1, len(text.split()))
            return LlmResult(
                text=text,
                first_tokens=first_tokens,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                metadata={"mode": "live", "model": self.model},
            )

        await asyncio.sleep(0.070)
        response = (
            "Start streaming every stage, reuse provider clients, keep prompts short, "
            "and move analytics writes off the critical path."
        )
        input_tokens = max(1, len(transcript.split()) + 12)
        output_tokens = max(1, len(response.split()))
        return LlmResult(
            text=response,
            first_tokens=response.split()[:6],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            metadata={"mode": "mock" if not self.api_key else "configured", "model": self.model},
        )

    async def stream_generate(self, transcript: str):
        if self.api_key:
            try:
                async for event in self._live_stream_generate(transcript):
                    yield event
                return
            except httpx.HTTPError as exc:
                async for event in self._mock_stream_generate(transcript, f"openai_error:{type(exc).__name__}"):
                    yield event
                return

        async for event in self._mock_stream_generate(transcript, "missing_api_key"):
            yield event

    async def _mock_stream_generate(self, transcript: str, reason: str):
        result = await self._mock_generate(transcript, reason)
        words = result.text.split()
        for index in range(0, len(words), 4):
            chunk = " ".join(words[index : index + 4])
            yield {"type": "delta", "text": f"{chunk} "}
            await asyncio.sleep(0.025)
        yield {
            "type": "complete",
            "text": result.text,
            "input_tokens": result.input_tokens,
            "output_tokens": result.output_tokens,
            "first_tokens": result.first_tokens,
            "metadata": result.metadata,
        }

    async def _live_stream_generate(self, transcript: str):
        output_parts: list[str] = []
        first_tokens: list[str] = []
        input_tokens = max(1, len(transcript.split()) + 12)
        output_tokens = 0
        async with self.client.stream(
            "POST",
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a concise voice assistant. Reply in one or two short sentences.",
                    },
                    {"role": "user", "content": transcript},
                ],
                "stream": True,
                "stream_options": {"include_usage": True},
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = line.removeprefix("data: ").strip()
                if data == "[DONE]":
                    break
                event = json.loads(data)
                choice = (event.get("choices") or [{}])[0]
                delta = (choice.get("delta") or {}).get("content", "")
                if delta:
                    output_parts.append(delta)
                    if len(first_tokens) < 6:
                        first_tokens.extend(delta.split()[: 6 - len(first_tokens)])
                    yield {"type": "delta", "text": delta}
                usage = event.get("usage") or {}
                if usage:
                    input_tokens = usage.get("input_tokens") or input_tokens
                    input_tokens = usage.get("prompt_tokens") or input_tokens
                    output_tokens = usage.get("output_tokens") or output_tokens
                    output_tokens = usage.get("completion_tokens") or output_tokens

        text = "".join(output_parts).strip()
        if not output_tokens:
            output_tokens = max(1, len(text.split()))
        yield {
            "type": "complete",
            "text": text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "first_tokens": first_tokens,
            "metadata": {"mode": "live", "model": self.model},
        }

    async def _mock_generate(self, transcript: str, reason: str = "missing_api_key") -> LlmResult:
        await asyncio.sleep(0.070)
        response = (
            "Start streaming every stage, reuse provider clients, keep prompts short, "
            "and move analytics writes off the critical path."
        )
        input_tokens = max(1, len(transcript.split()) + 12)
        output_tokens = max(1, len(response.split()))
        return LlmResult(
            text=response,
            first_tokens=response.split()[:6],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            metadata={"mode": "mock", "reason": reason, "model": self.model},
        )
