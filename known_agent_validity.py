"""Known-agent check: which score ranks a self-monitoring agent above a constant one?

    python3 known_agent_validity.py        (needs numpy; no model calls; seed 0)

Each agent answers n items correctly with probability acc and sees a noisy signal z = d*correct + N(0,1).
  calibrated: reports the exact probability of being correct given z
  shifted:    reports acc + 0.1*(z - d*acc), rounded to 0.05 (discriminates, imperfectly calibrated)
  constant:   reports acc every time (no self-monitoring)
"""
import numpy as np

REPS = 4000

def ece(c, y):
    bins = np.minimum((c * 5).astype(int), 4)
    return sum(np.abs(((c - y) * (bins == k)).sum(1)) for k in range(5)) / c.shape[1]

def auroc(c, y):
    out = np.full(len(c), np.nan)
    for i, (ci, yi) in enumerate(zip(c, y)):
        pos, neg = ci[yi == 1], ci[yi == 0]
        if len(pos) and len(neg):
            d = pos[:, None] - neg[None, :]
            out[i] = (d > 0).mean() + 0.5 * (d == 0).mean()
    return out

def share_above(a, b):
    tie = np.isclose(a, b)
    return np.mean(np.where(tie, 0.5, a > b))

def main():
    rng = np.random.default_rng(0)
    print("agent      d  acc    n  share of samples ranked above the constant agent: 1-ECE Brier AUROC | AUROC undefined")
    for d in (1.0, 2.0):
        for acc in (0.6, 0.8, 0.9, 0.95):
            for n in (34, 120, 300):
                y = (rng.random((REPS, n)) < acc).astype(float)
                z = d * y + rng.standard_normal((REPS, n))
                agents = {
                    "calibrated": 1 / (1 + np.exp(-(np.log(acc / (1 - acc)) + d * z - d * d / 2))),
                    "shifted": np.round(np.clip(acc + 0.1 * (z - d * acc), 0, 1) * 20) / 20,
                }
                const = np.full((REPS, n), acc)
                e0, b0 = ece(const, y), ((const - y) ** 2).mean(1)
                for name, c in agents.items():
                    a = auroc(c, y)
                    ok = ~np.isnan(a)
                    print(f"{name:10s} {d:.0f} {acc:.2f} {n:4d}  {share_above(-ece(c, y), -e0):.2f} "
                          f"{share_above(-((c - y) ** 2).mean(1), -b0):.2f} {share_above(a[ok], 0.5):.2f} | {1 - ok.mean():.2f}")

if __name__ == "__main__":
    main()
