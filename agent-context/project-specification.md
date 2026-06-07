# Voice Agent Observability & Cost Intelligence Platform

This project implements a production-inspired streaming voice pipeline:

Microphone -> STT -> LLM -> TTS -> Speaker playback

The local implementation ships with mock provider behavior so the API and dashboard can run without external credentials. Provider classes are structured around Deepgram, OpenAI GPT-4o-mini, and Cartesia, and can be extended to call live SDKs.

## Focus Areas

- Stage-level latency measurement
- End-to-end latency measurement
- Approximate per-request cost tracking
- Provider-aware cost simulation
- SQLite request and metric storage
- Operations dashboard for latency, cost, requests, and provider benchmarking

