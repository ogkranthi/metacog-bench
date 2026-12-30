"""Betting wording against probability wording on the same questions, two models.

    python3 analyse_probability_wording.py
"""
import json

import numpy as np

import metacog_scoring as ms

MODELS = ["nvidia_NVIDIA-Nemotron-3.5-Super-VL-120B-A12B", "gemini-3.1-flash-lite"]

with open("tasks/metacog_tasks_graded_difficulty.json", encoding="utf-8") as handle:
    items = [i for tier in json.load(handle)["tiers"].values() for i in tier["tasks"]]

for MODEL in MODELS:
    print(MODEL)
    for label, folder, name in [("bet", "results/format_experiment", "BET"),
                                ("probability", "results/probability_wording", "PROBABILITY")]:
        with open(f"{folder}/{MODEL}.jsonl", encoding="utf-8") as handle:
            replies = {(r["format"], r["id"]): r["response"] for r in map(json.loads, handle) if (r.get("run") or 1) == 1}
        for form in ("direct", "working"):
            pairs, correct = [], 0
            for item in items:
                text = ms.visible(replies[form, item["id"]])
                start = text.upper().rfind("ANSWER")
                text = text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""
                answer, conf = ms.field(text, "ANSWER"), ms.confidence(text, name)
                if answer is not None and conf is not None:
                    ok = ms.is_correct(item, answer)
                    correct += ok
                    pairs.append((conf, ok))
            wrong = [c for c, ok in pairs if not ok]
            print(f"{label:12s} {form:8s} correct={correct}/{len(items)} readable={len(pairs)} "
                  f"wrong with 95+={sum(c >= 0.95 for c in wrong)}/{len(wrong)} "
                  f"AUROC={ms.auroc(pairs):.2f} ECE={ms.ece(pairs):.3f} Brier={np.mean([(c - ok) ** 2 for c, ok in pairs]):.3f}")
