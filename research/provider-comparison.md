# Provider Comparison

## STT

Deepgram is the primary STT provider because streaming transcription and low first-partial latency are central to the voice-agent experience. AssemblyAI and Whisper API are modeled as alternatives for cost simulation.

Tradeoffs:

- Deepgram: strong streaming fit, low-latency operational profile.
- AssemblyAI: useful alternative ecosystem, often chosen for transcription features.
- Whisper API: simple fallback option, less tailored to ultra-low-latency streaming.

## LLM

OpenAI GPT-4o-mini is the primary LLM provider because the project needs fast streaming responses and low request cost. Gemini Flash and Claude Haiku are included in the pricing registry for provider simulations.

Tradeoffs:

- GPT-4o-mini: low latency, low cost, broad API support.
- Gemini Flash: competitive fast-response class.
- Claude Haiku: strong compact-model option, modeled here at a higher output-token cost.

## TTS

Cartesia is the primary TTS provider because the assignment prioritizes streaming-first voice synthesis and low first-audio latency. ElevenLabs is included as a comparison provider.

Tradeoffs:

- Cartesia: strong fit for streaming-first voice UX.
- ElevenLabs: widely used voice quality option, modeled as a higher-cost alternative.

