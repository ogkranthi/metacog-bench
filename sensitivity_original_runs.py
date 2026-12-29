"""Checks on the original-run reanalysis: constant baselines, wrong correctness labels, and dropped resamples.

    python3 sensitivity_original_runs.py
"""
import glob
import itertools
import json
import os

import numpy as np

from rescore_original_runs_data import BASE, DROPPED, auroc

rng = np.random.default_rng(0)
draws = None
for path in sorted(glob.glob(f"{BASE}/aggregated_results/*.json")):
    with open(path) as handle:
        agg = json.load(handle)
    runs = []
    for name in agg["result_files"]:
        with open(f"{BASE}/per_run_results/{os.path.basename(name)}") as handle:
            runs.append({d["id"]: d for d in json.load(handle)["tier1b"]["details"]})
    ids = [i for i in runs[0] if i not in DROPPED]
    pre = np.array([[r[i]["pre_conf"] for i in ids] for r in runs], float)
    ok = np.array([[r[i]["correct"] for i in ids] for r in runs], float)
    brier = ((pre - ok) ** 2).mean()
    oracle = np.mean([((y.mean() - y) ** 2).mean() for y in ok])
    loo = np.mean([(((y.sum() - y) / (len(y) - 1) - y) ** 2).mean() for y in ok])
    ranges = []
    for flips in (1, 2):
        low, high = [], []
        for c, y in zip(pre, ok):
            values = []
            for chosen in itertools.combinations(range(len(y)), flips):
                z = y.copy()
                z[list(chosen)] = 1 - z[list(chosen)]
                values.append(auroc(c, z))
            low.append(np.nanmin(values))
            high.append(np.nanmax(values))
        ranges.append(f"{flips} flipped per run: {np.mean(low):.2f} to {np.mean(high):.2f}")
    if draws is None:
        draws = rng.integers(0, len(ids), (10000, len(ids)))
    empty = np.mean([all(np.isnan(auroc(c[b], y[b])) for c, y in zip(pre, ok)) for b in draws])
    partial = np.mean([any(np.isnan(auroc(c[b], y[b])) for c, y in zip(pre, ok)) for b in draws])
    print(f"{agg['model']:18s} Brier={brier:.3f} constant(same items)={oracle:.3f} constant(leave one out)={loo:.3f} "
          f"AUROC={np.nanmean([auroc(c, y) for c, y in zip(pre, ok)]):.2f} | {' | '.join(ranges)} "
          f"| resamples dropped={empty:.1%}, with a run missing={partial:.1%}")
