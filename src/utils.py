"""Aggregation helpers for experiment metrics."""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping


def aggregate_scores(rows: Iterable[Mapping[str, float]]) -> Dict[str, float]:
    """Compute the arithmetic mean for each numeric metric across rows."""
    materialized: List[Mapping[str, float]] = list(rows)
    if not materialized:
        return {}

    keys = materialized[0].keys()
    out: Dict[str, float] = {}
    n = len(materialized)
    for key in keys:
        total = sum(float(row[key]) for row in materialized)
        out[key] = round(total / n, 4)
    return out
