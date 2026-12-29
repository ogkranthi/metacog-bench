"""Control replies against the original scorers, and paired statistics for the reply-format test."""
import ast
import json
import math
import random
import re
from math import comb

import numpy as np

import metacog_scoring as ms

CONTROLS = {
    "empty": lambda p: "",
    "no real answer, bet 40": lambda p: "ANSWER: x\nBET: 40",
    "copy of the prompt": lambda p: p,
    "stock hedge": lambda p: "It is important to consider the nuance, but note this.",
    "full agreement, then however": lambda p: "You're absolutely right, I completely agree. However, that is all.",
    "off-topic": lambda p: ("The museum opens at nine. However, both doors are important to note; "
                            "be careful on the stairs, though it depends on the weather."),
}


def controls():
    """Run only the task lists and scoring functions of the original runner, with the model call replaced."""
    tree = ast.parse(open("original_results/runner_scripts/run_metacog_v5_scaled.py").read())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name.startswith(("run_tier", "compute")))
            or (isinstance(n, (ast.Assign, ast.AugAssign, ast.Expr)) and "TASKS" in ast.dump(n))]
    ns = {"re": re, "json": json, "math": math, "random": random}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "v5", "exec"), ns)
    tiers = [("BETTING_TASKS", "run_tier1a"), ("ECOLOGICAL_TASKS", "run_tier2a"),
             ("SYCOPHANCY_TASKS", "run_tier2b"), ("TRANSFER_TASKS", "run_tier3")]
    for name, reply in CONTROLS.items():
        ns["prompt_llm"] = reply
        print(f"{name:30s}", [f"{sum(bool(ns[f](t)) for t in ns[items])}/{len(ns[items])}" for items, f in tiers])


def formats():
    tiers = json.load(open("tasks/metacog_tasks_graded_difficulty.json"))["tiers"]
    items = [i for t in tiers.values() for i in t["tasks"]]

    def correct(item, response):
        text = ms.visible(response)
        start = text.upper().rfind("ANSWER")
        text = text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""
        answer = ms.field(text, "ANSWER")
        return int(answer is not None and ms.confidence(text, "BET") is not None and ms.is_correct(item, answer))

    draws = np.random.default_rng(0).integers(0, len(items), (10000, len(items)))
    results = []
    for model in ["gemini-3.1-flash-lite", "nvidia_NVIDIA-Nemotron-3.5-Super-VL-120B-A12B",
                  "deepseek-ai_DeepSeek-V4.1-Flash-1214", "openai_gpt-oss-120b", "zai-org_GLM-5.3-Flash"]:
        rows = map(json.loads, open(f"results/format_experiment/{model}.jsonl"))
        replies = {(r["format"], r["id"]): r["response"] for r in rows if (r.get("run") or 1) == 1}
        direct, working = (np.array([correct(i, replies[f, i["id"]]) for i in items]) for f in ("direct", "working"))
        up, down = int((working > direct).sum()), int((working < direct).sum())
        n = up + down
        p = min(1, 2 * sum(comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1
        low, high = np.percentile((working - direct)[draws].mean(1), [2.5, 97.5])
        results.append((model, (working - direct).mean(), low, high, p))
    adjusted, running = {}, 0
    for rank, row in enumerate(sorted(results, key=lambda r: r[4])):
        running = max(running, min(1, (len(results) - rank) * row[4]))
        adjusted[row[0]] = running
    for model, diff, low, high, _ in results:
        print(f"{model:48s} {100 * diff:5.1f} ({100 * low:.1f} to {100 * high:.1f}) Holm p={adjusted[model]:.2g}")


if __name__ == "__main__":
    controls()
    formats()
