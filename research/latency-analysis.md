# Latency Analysis

## Measured Stages

- STT latency: speech start to first transcript.
- LLM latency: prompt sent to first token.
- TTS latency: text sent to first audio chunk.
- End-to-end latency: speech start to first playable audio.

## Bottleneck Hypotheses

The most likely bottlenecks are:

- STT endpointing and first partial transcript timing.
- LLM first-token latency when prompts grow or provider load increases.
- TTS first-audio latency for longer text buffers.
- Audio format conversions when provider-preferred formats are not used.

## Optimization Choices

- Provider clients are initialized at startup and reused.
- Mock pipeline models streaming checkpoints rather than batch-only behavior.
- Prompting is intentionally short.
- Usage and cost persistence happen after provider execution.
- Stored usage metrics are reused for cost simulation, avoiding alternate-provider calls.

