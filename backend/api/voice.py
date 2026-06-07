from __future__ import annotations

from fastapi import APIRouter, Request, WebSocket

from models.request import VoiceRequest, VoiceResponse

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post("/run", response_model=VoiceResponse)
async def run_voice_agent(payload: VoiceRequest, request: Request) -> VoiceResponse:
    return await request.app.state.voice_pipeline.run(payload)


@router.websocket("/stream")
async def stream_voice_agent(websocket: WebSocket) -> None:
    await websocket.app.state.streaming_voice_pipeline.run(websocket)
