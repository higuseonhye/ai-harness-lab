"""Entry point for the local mock evaluation harness."""

from __future__ import annotations

import json

from experiment import run_experiment


def main() -> None:
    results = run_experiment()
    print(json.dumps({"final": results["aggregated"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
