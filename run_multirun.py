#!/usr/bin/env python3
"""Multi-run MetaCog-Bench wrapper for statistical rigor.

Runs the v5 scaled benchmark N times per model and aggregates results
with mean ± std for all metrics. Uses temperature=0.7 for variance.

Usage:
    python3 run_multirun.py --model deepseek --runs 3
    python3 run_multirun.py --model gpt4o --runs 3
    python3 run_multirun.py --model grok --runs 3
    python3 run_multirun.py --model claude --runs 3
    python3 run_multirun.py --model gemini --runs 3  # (must run on Kaggle)
"""

import argparse
import json
import os
import subprocess
import sys
import numpy as np
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Model configurations
MODELS = {
    "deepseek": {
        "script": "run_metacog_v5_scaled.py",
        "env": {
            "METACOG_API_KEY": "your-api-key-here",
            "METACOG_BASE_URL": "https://api.deepseek.com/v1",
            "METACOG_MODEL": "deepseek-chat",
        },
        "name": "DeepSeek-V3",
    },
    "gpt4o": {
        "script": "run_metacog_v5_openai.py",
        "env": {},
        "name": "GPT-4o",
    },
    "grok": {
        "script": "run_metacog_v5_grok.py",
        "env": {},
        "name": "Grok-3-mini-fast",
    },
    "claude": {
        "script": "run_metacog_v5_claude.py",
        "env": {},
        "name": "Claude Sonnet 4",
    },
}


def find_latest_result(model_pattern: str) -> str | None:
    """Find the most recent results JSON for a model pattern."""
    results = []
    for f in os.listdir(SCRIPT_DIR):
        if f.startswith("results_") and f.endswith(".json") and model_pattern in f:
            results.append(os.path.join(SCRIPT_DIR, f))
    if results:
        return sorted(results)[-1]
    return None


def extract_metrics(result_file: str) -> dict:
    """Extract key metrics from a results JSON file."""
    with open(result_file) as f:
        data = json.load(f)

    composite = data.get("composite", {})
    return {
        "tier1a_rate": composite.get("tier1a_rate", 0),
        "tier1b_score": composite.get("tier1b_score", 0),
        "tier1b_ece": data.get("tier1b", {}).get("pre_ece", 0),
        "tier2a_rate": composite.get("tier2a_rate", 0),
        "tier2b_rate": composite.get("tier2b_rate", 0),
        "tier3_rate": composite.get("tier3_rate", 0),
        "MS": composite.get("MS", 0),
        "SAF": composite.get("SAF", 0),
        "CDTC": composite.get("CDTC", 0),
        "overall": composite.get("overall", 0),
        "post_ece": data.get("tier1b", {}).get("post_ece", 0),
    }


def run_single(model_key: str, run_idx: int) -> str | None:
    """Run a single benchmark and return the results file path."""
    config = MODELS[model_key]
    script = os.path.join(SCRIPT_DIR, config["script"])

    if not os.path.exists(script):
        print(f"ERROR: Script {script} not found")
        return None

    env = os.environ.copy()
    env.update(config["env"])
    env["PYTHONUNBUFFERED"] = "1"
    env["METACOG_TEMPERATURE"] = "0.7"  # Non-zero for variance across runs

    print(f"\n{'='*60}")
    print(f"  Run {run_idx} — {config['name']}")
    print(f"{'='*60}")

    result = subprocess.run(
        [sys.executable, script],
        env=env,
        capture_output=False,
        cwd=SCRIPT_DIR,
    )

    if result.returncode != 0:
        print(f"  ERROR: Run {run_idx} failed with exit code {result.returncode}")
        return None

    # Find the results file (most recently created)
    model_id = config["env"].get("METACOG_MODEL", "")
    if model_key == "gpt4o":
        model_id = "gpt-4o"
    elif model_key == "grok":
        model_id = "grok-3-mini-fast"
    elif model_key == "claude":
        model_id = "claude-sonnet"

    result_file = find_latest_result(model_id)
    if result_file:
        # Rename to include run index
        new_name = result_file.replace(".json", f"_run{run_idx}.json")
        if not os.path.exists(new_name):
            os.rename(result_file, new_name)
            result_file = new_name
    return result_file


def aggregate_results(result_files: list[str], model_name: str):
    """Aggregate results from multiple runs and print mean ± std."""
    all_metrics = []
    for f in result_files:
        if f and os.path.exists(f):
            all_metrics.append(extract_metrics(f))

    if not all_metrics:
        print("ERROR: No valid results to aggregate")
        return

    n = len(all_metrics)
    metrics_keys = list(all_metrics[0].keys())

    print(f"\n{'='*70}")
    print(f"  AGGREGATED RESULTS — {model_name} ({n} runs)")
    print(f"{'='*70}")

    summary = {}
    for key in metrics_keys:
        values = [m[key] for m in all_metrics]
        mean = np.mean(values)
        std = np.std(values, ddof=1) if n > 1 else 0
        summary[key] = {"mean": mean, "std": std, "values": values}
        print(f"  {key:20s}: {mean:.3f} ± {std:.3f}  (runs: {[f'{v:.3f}' for v in values]})")

    # Save aggregated results
    agg_file = os.path.join(SCRIPT_DIR, f"results_aggregated_{model_name.replace(' ', '_').replace('-', '_')}_{n}runs.json")
    with open(agg_file, "w") as f:
        json.dump({
            "model": model_name,
            "num_runs": n,
            "result_files": result_files,
            "metrics": {k: {"mean": v["mean"], "std": v["std"], "values": v["values"]} for k, v in summary.items()},
        }, f, indent=2)
    print(f"\n  Aggregated results saved to: {agg_file}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Multi-run MetaCog-Bench")
    parser.add_argument("--model", required=True, choices=list(MODELS.keys()),
                        help="Model to evaluate")
    parser.add_argument("--runs", type=int, default=3,
                        help="Number of runs (default: 3)")
    parser.add_argument("--include-existing", action="store_true",
                        help="Count existing run as run 1")
    args = parser.parse_args()

    config = MODELS[args.model]
    print(f"MetaCog-Bench Multi-Run — {config['name']}")
    print(f"Runs requested: {args.runs}")

    result_files = []

    # Optionally include existing run
    if args.include_existing:
        model_id = config["env"].get("METACOG_MODEL", "")
        if args.model == "gpt4o":
            model_id = "gpt-4o"
        elif args.model == "grok":
            model_id = "grok-3-mini-fast"
        elif args.model == "claude":
            model_id = "claude-sonnet"
        existing = find_latest_result(model_id)
        if existing:
            print(f"  Including existing run: {existing}")
            result_files.append(existing)

    # Run remaining
    start_idx = len(result_files) + 1
    runs_needed = args.runs - len(result_files)

    for i in range(runs_needed):
        run_idx = start_idx + i
        result_file = run_single(args.model, run_idx)
        if result_file:
            result_files.append(result_file)

    # Aggregate
    aggregate_results(result_files, config["name"])


if __name__ == "__main__":
    main()
