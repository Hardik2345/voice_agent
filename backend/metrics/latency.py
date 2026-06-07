from __future__ import annotations

from models.metrics import LatencySummary
from metrics.percentiles import percentile


def summarize(values: list[float]) -> LatencySummary:
    if not values:
        return LatencySummary(avg_ms=0, max_ms=0, p50_ms=0, p95_ms=0, p99_ms=0)
    return LatencySummary(
        avg_ms=sum(values) / len(values),
        max_ms=max(values),
        p50_ms=percentile(values, 0.50),
        p95_ms=percentile(values, 0.95),
        p99_ms=percentile(values, 0.99),
    )

