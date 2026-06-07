from __future__ import annotations

from metrics.percentiles import percentile


def test_percentile_interpolates_sorted_values() -> None:
    assert percentile([100, 200, 300, 400], 0.50) == 250
    assert percentile([100, 200, 300, 400], 0.95) == 385

