"""Shared definitions for the original-run checks."""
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


