"""Score the replication on new questions (heldout_replication_protocol.md).

    python3 analyse_heldout_replication.py
"""
import numpy as np

import analyse_strength_tests as s

FILES = {"default": "results/heldout/default/qwen_qwen3.8-27b.jsonl",
         "high": "results/heldout/high/qwen_qwen3.8-27b__high.jsonl"}


def main():
    items = s.load_items("tasks/metacog_tasks_heldout.json")
    cells = {}
    for effort, path in FILES.items():
        replies = s.rows(path)
        cells[effort] = [s.cell(items, replies, 1, form) for form in s.FORMATS]
        p = s.paired(*cells[effort])
        print(f"{effort}: working minus direct {p['diff']:+.1f} ({p['low']:+.1f} to {p['high']:+.1f}) p={p['p']:.3g}")
        for form, c in zip(s.FORMATS, cells[effort]):
            s.show(form, c)
            print(f"    mean bet {100 * c['bet']:.1f}, unreadable {c['unread']}")
    gap = {e: c[1]["correct"] - c[0]["correct"] for e, c in cells.items()}
    x = gap["default"] - gap["high"]
    boot = x[np.random.default_rng(0).integers(0, len(x), (10000, len(x)))].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    print(f"gap at default minus gap at high: {100 * x.mean():+.1f} ({100 * lo:+.1f} to {100 * hi:+.1f})")


if __name__ == "__main__":
    main()
