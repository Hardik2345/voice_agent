# Voice Agent Observability & Cost Intelligence

Production-inspired voice AI project for a streaming pipeline:

`Speech -> Text -> LLM -> Speech`

The implementation focuses on latency measurement, cost tracking, provider benchmarking, and an operations dashboard. It uses live Deepgram, OpenAI, and Cartesia calls when API keys are configured, and falls back to local mock behavior when credentials or recorded audio are absent.

## Stack

- Backend: Python 3.12, FastAPI, SQLite, Pipecat dependency included
- Providers: Deepgram STT, OpenAI GPT-4o-mini LLM, Cartesia TTS
- Frontend: React, TypeScript, Vite, Material UI, Recharts

## Run Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

API: `http://localhost:8000`

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard: `http://localhost:5173`

## Generate Sample Data

Use the dashboard `Run sample` button for a local fallback turn, `Record` for record-then-process audio, or `Stream` for the WebSocket streaming voice path.

You can also call:

```bash
curl -X POST http://localhost:8000/voice/run \
  -H "Content-Type: application/json" \
  -d '{"audio_duration_seconds":4.2}'
```

For live STT, include `audio_base64` and `audio_mime_type`:

```json
{
  "audio_duration_seconds": 4.2,
  "audio_mime_type": "audio/webm",
  "audio_base64": "..."
}
```

## Key Endpoints

- `POST /voice/run`: runs the voice pipeline, returns synthesized audio, and stores request metrics.
- `WebSocket /voice/stream`: streams microphone chunks to the backend, emits transcript/text/audio events, and stores final turn metrics.
- `GET /dashboard/overview`: KPI summary.
- `GET /metrics/latency`: stage latency series and percentiles.
- `GET /metrics/costs`: actual costs and provider simulations.
- `GET /dashboard/requests`: persisted request logs.
- `POST /dashboard/simulate-costs`: simulate provider costs from usage metrics.

## Architecture

Backend ownership boundaries follow the assignment:

- `api/`: FastAPI routes only
- `services/`: orchestration, cost, latency, analytics
- `providers/`: replaceable STT, LLM, and TTS provider interfaces
- `benchmarking/`: pricing registry and simulation engine
- `metrics/`: percentile and latency summaries
- `repositories/`: SQLite persistence access
- `database/`: database setup

## Cost Model

Each request stores:

- Audio duration
- Input tokens
- Output tokens
- TTS characters

The simulator estimates what the same usage would have cost across alternate STT, LLM, and TTS providers without invoking those providers.

## Live Provider Behavior

- Deepgram `/v1/listen` runs for record-then-process requests when `DEEPGRAM_API_KEY` and request audio are present.
- Deepgram WebSocket STT runs for `/voice/stream` when `DEEPGRAM_API_KEY` is present.
- OpenAI Chat Completions streaming runs when `OPENAI_API_KEY` is present.
- Cartesia `/tts/bytes` streaming runs when `CARTESIA_API_KEY` is present.
- Missing credentials fall back to deterministic local behavior so the dashboard still works.

## Streaming Architecture

The streaming path is turn-oriented:

```text
Browser mic chunks
-> WebSocket /voice/stream
-> Deepgram streaming STT
-> final utterance transcript
-> OpenAI streaming text deltas
-> Cartesia streaming TTS by phrase
-> audio chunks back to browser
-> phrase playback in the browser
```

The backend records first-event metrics in `provider_metadata.streaming_latency`, including first token and first audio byte timing.
