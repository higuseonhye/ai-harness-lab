"""YAML-driven experiment runner: models x inputs -> scores -> aggregates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml

from evaluator import Evaluator
from model import get_model
from utils import aggregate_scores

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "configs" / "experiments.yaml"


def run_experiment(config_path: Path | None = None) -> Dict[str, Any]:
    path = config_path or DEFAULT_CONFIG
    with path.open(encoding="utf-8") as handle:
        cfg = yaml.safe_load(handle)

    models: List[str] = cfg["models"]
    inputs: List[str] = cfg["inputs"]

    evaluator = Evaluator()
    per_run: List[Dict[str, Any]] = []
    score_rows: List[Dict[str, float]] = []

    for model_name in models:
        model = get_model(model_name)
        for prompt in inputs:
            response = model.generate(prompt)
            scores = evaluator.score(prompt, response, model_name)
            record = {
                "model": model_name,
                "input": prompt,
                "response": response,
                "scores": scores,
            }
            per_run.append(record)
            score_rows.append(scores)
            print(json.dumps(record, ensure_ascii=False))

    aggregated = aggregate_scores(score_rows)
    return {"runs": per_run, "aggregated": aggregated}
