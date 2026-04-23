# AI Harness Lab

Make LLM systems measurable, reliable, and production-ready.

## Problem

- LLM outputs are inconsistent across models, prompts, and releases.
- Teams ship without a measurement system, so regressions show up in production instead of in metrics.

## Solution

- A small **evaluation harness** that scores model outputs (here: mock scores, no API keys).
- An **experiment pipeline** driven by YAML so you can compare models and inputs in one run.

## Quick start

```bash
pip install -r requirements.txt
python src/main.py
```

Configuration lives in `configs/experiments.yaml` (models and prompts). Results print per run, then a final JSON aggregate.

## Example output

Per-run lines are single JSON objects; the program ends with a pretty-printed aggregate:

```json
{
  "final": {
    "accuracy": 3.5425,
    "completeness": 3.8775,
    "hallucination": 1.0325
  }
}
```

*(Numbers vary run to run because scores are mock-randomized within fixed ranges.)*

## Philosophy

- **Evaluation > intuition** — decide with numbers and traces, not vibes.
- **Systems > prompts** — reliable harnesses and pipelines beat one-off prompt tweaks.

## Project layout

```
ai-harness-lab/
├── README.md
├── requirements.txt
├── configs/
│   └── experiments.yaml
└── src/
    ├── main.py
    ├── model.py
    ├── evaluator.py
    ├── experiment.py
    └── utils.py
```
