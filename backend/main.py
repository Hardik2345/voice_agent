from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.dashboard import router as dashboard_router
from api.metrics import router as metrics_router
from api.voice import router as voice_router
from database.sqlite import init_database
from providers.llm.openai_provider import OpenAiLlmProvider
from providers.stt.deepgram import DeepgramSttProvider
from providers.stt.deepgram_streaming import DeepgramStreamingSttProvider
from providers.tts.cartesia import CartesiaTtsProvider
from services.streaming_voice_pipeline import StreamingVoicePipeline
from services.voice_pipeline import VoicePipeline
from utils.logging import configure_logging


def create_app() -> FastAPI:
    load_dotenv()
    configure_logging()
    init_database()

    app = FastAPI(title="Voice Agent Observability & Cost Intelligence API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    stt_provider = DeepgramSttProvider()
    streaming_stt_provider = DeepgramStreamingSttProvider()
    llm_provider = OpenAiLlmProvider()
    tts_provider = CartesiaTtsProvider()
    app.state.voice_pipeline = VoicePipeline(
        stt_provider=stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
    app.state.streaming_voice_pipeline = StreamingVoicePipeline(
        stt_provider=streaming_stt_provider,
        llm_provider=llm_provider,
        tts_provider=tts_provider,
    )
    app.include_router(voice_router)
    app.include_router(metrics_router)
    app.include_router(dashboard_router)
    return app


app = create_app()
