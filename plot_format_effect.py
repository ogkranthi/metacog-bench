"""Accuracy of eight models with a direct answer and with working shown (paper figure).

    python3 plot_format_effect.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analyse_strength_tests import FORMATS, MODELS, cell, load_items, rows

plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})


def wilson(k, n, z=1.96):
    centre = (k + z * z / 2) / (n + z * z)
    half = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return 100 * (centre - half), 100 * (centre + half)


items = load_items("tasks/metacog_tasks_graded_difficulty.json")
data = []
for name, stem in MODELS:
    replies = rows(f"results/format_experiment/{stem}.jsonl")
    runs = {run: [cell(items, replies, run, f) for f in FORMATS] for run in sorted({k[0] for k in replies})}
    data.append((name, {r: c for r, c in runs.items() if all(x["asked"] == len(items) for x in c)}))
data.sort(key=lambda d: d[1][1][1]["k"] - d[1][1][0]["k"], reverse=True)

fig, ax = plt.subplots(figsize=(6.3, 3.6))
styles = [("Direct answer", "#C4540A", "o", "white"), ("Working shown", "#1F5A99", "s", "#1F5A99")]
for y, (name, runs) in enumerate(data):
    ax.plot([100 * c["k"] / 120 for c in runs[1]], [y, y], color="#BBBBBB", lw=1, zorder=1)
    for i, (label, colour, marker, face) in enumerate(styles):
        offset = -0.14 if i == 0 else 0.14
        k = runs[1][i]["k"]
        low, high = wilson(k, 120)
        ax.plot([low, high], [y + offset] * 2, color=colour, lw=1, zorder=2)
        ax.plot(100 * k / 120, y + offset, marker, ms=5.5, mec=colour, mfc=face, zorder=3,
                label=label + ", first run" if y == 0 else None)
        if 2 in runs:
            ax.plot(100 * runs[2][i]["k"] / 120, y + offset, "x", ms=5, color="black", zorder=4,
                    label="Second run" if y == 0 and i == 0 else None)
ax.set_yticks(range(len(data)), [d[0] for d in data])
ax.set_ylim(len(data) - 0.5, -0.5)
ax.set_xlim(0, 102)
ax.set_xlabel("Correct of 120 questions (%)")
handles = dict(zip(*ax.get_legend_handles_labels()[::-1]))
order = ["Direct answer, first run", "Working shown, first run", "Second run"]
fig.legend([handles[k] for k in order], order, loc="upper center", ncols=3, frameon=False,
           fontsize=8)
fig.tight_layout(rect=(0, 0, 1, 0.92))
os.makedirs("paper/figures", exist_ok=True)
fig.savefig("paper/figures/format_effect.pdf")
fig.savefig("paper/figures/format_effect.png", dpi=200)
