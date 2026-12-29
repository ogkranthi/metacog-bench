"""Known-agent check: which score ranks a self-monitoring agent above a constant one?

    python3 known_agent_validity.py        (needs numpy; no model calls; seed 0)

Each agent answers n items correctly with probability acc and sees a noisy signal z = d*correct + N(0,1).
  calibrated: reports the exact probability of being correct given z
  shifted:    reports acc + 0.1*(z - d*acc), rounded to 0.05 (discriminates, imperfectly calibrated)
  constant:   reports acc every time (no self-monitoring)
"""
import numpy as np

REPS = 4000

def ece(c, y, m=5):
    bins = np.minimum((c * m).astype(int), m - 1)
    return sum(np.abs(((c - y) * (bins == k)).sum(1)) for k in range(m)) / c.shape[1]

def ece_equal_mass(c, y, m=10):
    """Equal-mass bins that never split tied confidences: a tied group goes to the bin of its lowest rank."""
    n = c.shape[1]
    order = np.argsort(c, axis=1, kind="stable")
    conf = np.take_along_axis(c, order, axis=1)
    diff = np.take_along_axis(c - y, order, axis=1)
    first = np.ones(conf.shape, bool)
    first[:, 1:] = conf[:, 1:] != conf[:, :-1]
    rank = np.maximum.accumulate(np.where(first, np.arange(n), 0), axis=1)
    bins = rank * m // n
    return sum(np.abs((diff * (bins == k)).sum(1)) for k in range(m)) / n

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

def sweep():
    """Calibrated agent against the constant agent, other separations and ECE estimators."""
    rng = np.random.default_rng(1)
    estimators = {"5 equal-width": lambda c, y: ece(c, y, 5), "10 equal-width": lambda c, y: ece(c, y, 10),
                  "15 equal-width": lambda c, y: ece(c, y, 15), "10 equal-mass": ece_equal_mass}
    print("\nsweep: share of samples (per cent) with the calibrated agent above the constant agent, min to max over "
          "accuracy 0.6/0.8/0.9/0.95 and 34/120/300 items")
    for d in (0.5, 1.0, 2.0, 3.0):
        shares = {name: [] for name in estimators}
        for acc in (0.6, 0.8, 0.9, 0.95):
            for n in (34, 120, 300):
                y = (rng.random((REPS, n)) < acc).astype(float)
                z = d * y + rng.standard_normal((REPS, n))
                c = 1 / (1 + np.exp(-(np.log(acc / (1 - acc)) + d * z - d * d / 2)))
                const = np.full((REPS, n), acc)
                for name, f in estimators.items():
                    shares[name].append(100 * share_above(-f(c, y), -f(const, y)))
        for name, s in shares.items():
            print(f"d={d} {name:15s} {min(s):.0f} to {max(s):.0f}")

if __name__ == "__main__":
    main()
    sweep()
