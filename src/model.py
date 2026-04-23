"""Mock LLM that returns deterministic-enough randomized text for local harness runs."""

from __future__ import annotations

import random
import string
from typing import List


class Model:
    def __init__(self, name: str) -> None:
        self.name = name
        self._rng = random.Random(hash(name) & 0xFFFFFFFF)

    def generate(self, prompt: str) -> str:
        """Return a mock completion influenced by model name and prompt."""
        suffix = "".join(
            self._rng.choices(string.ascii_lowercase + string.digits, k=8)
        )
        return (
            f"[{self.name}] Mock response to {prompt!r} "
            f"(token-ish suffix: {suffix})"
        )
