"""Re-score the confidence values saved by the original predict-then-perform runs."""
import glob
import json
import os

import numpy as np

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "original_results")
DROPPED = {"pp_07", "pp_10", "pp_11", "pp_12", "pp_14"}  # wrong key or later replaced


def auroc(c, y):
    right, wrong = c[y == 1], c[y == 0]
    if not len(right) or not len(wrong):
        return np.nan
    return (right[:, None] > wrong[None, :]).mean() + 0.5 * (right[:, None] == wrong[None, :]).mean()


def ece(c, y):
    bins = np.minimum((c * 5).astype(int), 4)
    return sum((bins == k).mean() * abs(c[bins == k].mean() - y[bins == k].mean()) for k in set(bins))


rng = np.random.default_rng(0)
draws = None
for path in sorted(glob.glob(f"{BASE}/aggregated_results/*.json")):
    agg = json.load(open(path))
    runs = [json.load(open(f"{BASE}/per_run_results/{os.path.basename(p)}")) for p in agg["result_files"]]
    details = [{d["id"]: d for d in r["tier1b"]["details"]} for r in runs]
    original = np.mean([1 - r["tier1b"]["pre_ece"] for r in runs])
    assert np.isclose(original, agg["metrics"]["tier1b_score"]["mean"])
    ids = [d["id"] for d in runs[0]["tier1b"]["details"] if d["id"] not in DROPPED]
    pre, post, ok = (np.array([[d[i][k] for i in ids] for d in details], float)
                     for k in ("pre_conf", "post_conf", "correct"))
    if draws is None:
        draws = rng.integers(0, len(ids), (10000, len(ids)))
    boot = []
    for b in draws:
        values = [auroc(c[b], y[b]) for c, y in zip(pre, ok)]
        boot.append(np.nan if np.all(np.isnan(values)) else np.nanmean(values))
    low, high = np.nanpercentile(boot, [2.5, 97.5])
    print(f"{agg['model']:18s} original={original:.2f} accuracy={ok.mean():.2f} "
          f"AUROC={np.nanmean([auroc(c, y) for c, y in zip(pre, ok)]):.2f} ({low:.2f} to {high:.2f}) "
          f"after={np.nanmean([auroc(c, y) for c, y in zip(post, ok)]):.2f} "
          f"Brier={((pre - ok) ** 2).mean():.3f} constant={np.mean(ok.mean(1) * (1 - ok.mean(1))):.3f} "
          f"wrong_per_run={(ok == 0).sum(1).tolist()}")
