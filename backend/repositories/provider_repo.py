from __future__ import annotations

from benchmarking.provider_registry import available_providers


def list_available_providers() -> dict[str, list[str]]:
    return available_providers()

