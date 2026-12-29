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
store = {}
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
    # every measure on the same 29 items
    for d, r in zip(details, runs):  # our ECE must reproduce the saved value on all 34 items
        c34 = np.array([v["pre_conf"] for v in d.values()]); y34 = np.array([v["correct"] for v in d.values()], float)
        assert np.isclose(ece(c34, y34), r["tier1b"]["pre_ece"])
    same = np.mean([1 - ece(c, y) for c, y in zip(pre, ok)])
    store[agg["model"]] = (pre, ok, same)
    print(f"{agg['model']:18s} original34={original:.2f} original29={same:.2f} accuracy={ok.mean():.2f} "
          f"AUROC={np.nanmean([auroc(c, y) for c, y in zip(pre, ok)]):.2f} ({low:.2f} to {high:.2f}) "
          f"after={np.nanmean([auroc(c, y) for c, y in zip(post, ok)]):.2f} "
          f"Brier={((pre - ok) ** 2).mean():.3f} constant={np.mean(ok.mean(1) * (1 - ok.mean(1))):.3f} "
          f"wrong_per_run={(ok == 0).sum(1).tolist()}")


# How sure can we be that the two measures order the models differently? Items resampled together for all models.
names = list(store)
score = np.full((len(draws), len(names)), np.nan)
area = score.copy()
for i, b in enumerate(draws):
    for j, m in enumerate(names):
        pre, ok, _ = store[m]
        score[i, j] = np.mean([1 - ece(c[b], y[b]) for c, y in zip(pre, ok)])
        values = [auroc(c[b], y[b]) for c, y in zip(pre, ok)]
        area[i, j] = np.nan if np.all(np.isnan(values)) else np.nanmean(values)
point = np.array([[store[m][2], np.nanmean([auroc(c, y) for c, y in zip(store[m][0], store[m][1])])] for m in names])
top = names.index("DeepSeek V3") if "DeepSeek V3" in names else int(point[:, 0].argmax())
print("\nOn 29 items, highest original score:", names[int(point[:, 0].argmax())], "| lowest AUROC:", names[int(point[:, 1].argmin())])
for j, m in enumerate(names):
    if j == top:
        continue
    ds, da = score[:, top] - score[:, j], area[:, top] - area[:, j]
    keep = ~np.isnan(da)
    print(f"{names[top]} minus {m}: score {point[top,0]-point[j,0]:+.3f} ({np.percentile(ds,2.5):+.3f} to {np.percentile(ds,97.5):+.3f}), "
          f"AUROC {point[top,1]-point[j,1]:+.2f} ({np.percentile(da[keep],2.5):+.2f} to {np.percentile(da[keep],97.5):+.2f}), "
          f"share of resamples ahead on score and behind on AUROC {np.mean((ds[keep]>0)&(da[keep]<0)):.2f}")
