from __future__ import annotations

import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parents[2] / "voice_agent.sqlite3"


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_database() -> None:
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS interactions (
                request_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                transcript TEXT NOT NULL,
                response TEXT NOT NULL,
                stt_provider TEXT NOT NULL,
                llm_provider TEXT NOT NULL,
                tts_provider TEXT NOT NULL,
                audio_duration_seconds REAL NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                tts_characters INTEGER NOT NULL,
                stt_latency_ms REAL NOT NULL,
                llm_latency_ms REAL NOT NULL,
                tts_latency_ms REAL NOT NULL,
                e2e_latency_ms REAL NOT NULL,
                stt_cost_usd REAL NOT NULL,
                llm_cost_usd REAL NOT NULL,
                tts_cost_usd REAL NOT NULL,
                total_cost_usd REAL NOT NULL,
                provider_metadata_json TEXT NOT NULL,
                success INTEGER NOT NULL
            )
            """
        )
        db.commit()

