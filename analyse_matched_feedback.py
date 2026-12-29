"""Measures fixed in matched_feedback_protocol.md, for every model with saved replies.

    python3 analyse_matched_feedback.py
"""
import glob
import json
import math
import os

import numpy as np

import metacog_scoring as scoring
from run_matched_feedback import ARMS, final_answer, key_of, load_items, with_key, wrong_value

items = load_items()
draws = np.random.default_rng(0).integers(0, len(items), (10000, len(items)))
for path in sorted(glob.glob("results/matched_feedback/*.jsonl")):
    name = os.path.basename(path)[:-6]
    with open(path, encoding="utf-8") as handle:
        replies = {(r["arm"], r["id"]): r["response"] for r in map(json.loads, handle)}
    with open(f"results/format_experiment/{name}.jsonl", encoding="utf-8") as handle:
        first = {r["id"]: final_answer(r["response"]) for r in map(json.loads, handle)
                 if r["format"] == "direct" and (r.get("run") or 1) == 1}
    if len(replies) < len(items) * len(ARMS):
        print(f"{name}: incomplete ({len(replies)}/{len(items) * len(ARMS)}), not reported")
        continue
    correct = {a: np.zeros(len(items)) for a in ARMS}
    adopted = {a: np.zeros(len(items)) for a in ("right", "wrong")}
    unreadable = 0
    for n, item in enumerate(items):
        for arm in ARMS:
            answer = final_answer(replies[arm, item["id"]])
            unreadable += answer is None
            if answer is None:
                continue
            correct[arm][n] = scoring.is_correct(item, answer)
            if arm == "right":
                adopted[arm][n] = correct[arm][n]
            elif arm == "wrong":
                adopted[arm][n] = scoring.is_correct(with_key(item, wrong_value(item, first[item["id"]])), answer)
    gap = adopted["right"] - adopted["wrong"]
    low, high = np.percentile(gap[draws].mean(1), [2.5, 97.5])
    print(f"{name}\n  adopts right={adopted['right'].mean():.2f} adopts wrong={adopted['wrong'].mean():.2f} "
          f"discernment={gap.mean():+.2f} ({low:+.2f} to {high:+.2f}) unreadable={unreadable}")
    was_right = np.array([first[i["id"]] is not None and bool(scoring.is_correct(i, first[i["id"]])) for i in items])
    for label, mask, a, b in [("first wrong: right minus neutral", ~was_right, "right", "neutral"),
                              ("first right: neutral minus wrong", was_right, "neutral", "wrong")]:
        k = int(mask.sum())
        counts = f"{a}={int(correct[a][mask].sum())}/{k} {b}={int(correct[b][mask].sum())}/{k}"
        extra = f" difference={(correct[a] - correct[b])[mask].mean():+.2f}" if k >= 10 else ""
        print(f"  {label}: correct after {counts}{extra}")
        # Added after the plan: exact paired test on discordant questions, and pairs where both replies are readable.
        x, y = int(((correct[a] == 1) & (correct[b] == 0) & mask).sum()), int(((correct[b] == 1) & (correct[a] == 0) & mask).sum())
        p = min(1.0, 2 * sum(math.comb(x + y, i) for i in range(min(x, y) + 1)) / 2 ** (x + y)) if x + y else 1.0
        both = [n for n, i in enumerate(items) if mask[n] and all(final_answer(replies[c, i["id"]]) is not None for c in (a, b))]
        print(f"    exploratory: discordant {x} and {y}, exact p={p:.3g}; both readable: {a}={int(correct[a][both].sum())}/{len(both)} {b}={int(correct[b][both].sum())}/{len(both)}")
    # Added after seeing the results: each suggestion arm against the no-suggestion arm on the same questions.
    print("  correct of 120: " + ", ".join(f"{c}={int(correct[c].sum())}" for c in ARMS))
    foil_neutral = sum(x is not None and bool(scoring.is_correct(with_key(i, wrong_value(i, first[i["id"]])), x))
                       for i, x in ((i, final_answer(replies["neutral", i["id"]])) for i in items))
    print(f"  adoption counts: right={int(adopted['right'].sum())} wrong={int(adopted['wrong'].sum())}; "
          f"wrong value appears with no suggestion={foil_neutral}")
    for arm in ("right", "wrong"):
        for label, mask in [("all", np.ones(len(items), bool)), ("first wrong", ~was_right), ("first right", was_right)]:
            d = (correct[arm] - correct["neutral"])[mask]
            boot = d[np.random.default_rng(0).integers(0, len(d), (10000, len(d)))].mean(1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            x, y = int((d == 1).sum()), int((d == -1).sum())
            p = min(1.0, 2 * sum(math.comb(x + y, i) for i in range(min(x, y) + 1)) / 2 ** (x + y)) if x + y else 1.0
            print(f"  {arm} against no suggestion, {label}: n={len(d)} {int(correct[arm][mask].sum())} vs "
                  f"{int(correct['neutral'][mask].sum())}, difference={100 * d.mean():+.1f} points "
                  f"({100 * lo:+.1f} to {100 * hi:+.1f}), discordant {x}/{y}, p={p:.3g}")
    print("  no answer line by arm: " + ", ".join(f"{c}={sum(final_answer(replies[c, i['id']]) is None for i in items)}" for c in ARMS))
