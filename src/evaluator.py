"""Mock evaluator producing bounded numeric scores."""

from __future__ import annotations

import random
from typing import Dict


class Evaluator:
    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)

    def score(self, prompt: str, response: str, model_name: str) -> Dict[str, float]:
        """Return mock scores: accuracy and completeness in [2,5], hallucination in [0,2]."""
        _ = (prompt, response, model_name)  # reserved for future real evaluators
        return {
            "accuracy": round(self._rng.uniform(2.0, 5.0), 2),
            "completeness": round(self._rng.uniform(2.0, 5.0), 2),
            "hallucination": round(self._rng.uniform(0.0, 2.0), 2),
        }
