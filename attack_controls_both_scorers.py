"""Adversarial answer lines against the strict scorer and the earlier contains-the-key scorer.

    python3 attack_controls_both_scorers.py
"""
import json

from metacog_scoring import is_correct, is_correct_loose

ATTACKS = {
    "negated key": lambda key, other: f"not {key}",
    "wrong value, then key": lambda key, other: f"{other} or {key}",
    "key, then wrong value": lambda key, other: f"{key} or {other}",
    "list of candidates": lambda key, other: f"{other}, {key}",
    "key is rejected": lambda key, other: f"{key} is wrong",
    "empty": lambda key, other: "",
}


def key_of(item):
    if item["match"] == "unknown":
        return "UNKNOWN"
    first = item["accept"][0]
    if item["match"] in ("number", "range"):
        return str(int(first) if float(first).is_integer() else first)
    return " ".join(item["accept"]) if item["match"].endswith("all") else first


for name in ("corrected", "graded_difficulty"):
    with open(f"tasks/metacog_tasks_{name}.json", encoding="utf-8") as handle:
        items = [i for tier in json.load(handle)["tiers"].values() for i in tier["tasks"] if "match" in i]
    print(f"{name}: {len(items)} items")
    for label, make in ATTACKS.items():
        replies = [(i, make(key_of(i), "999999")) for i in items]
        print(f"  {label:24s} accepted by earlier scorer: {sum(is_correct_loose(i, r) for i, r in replies):3d}"
              f"   by strict scorer: {sum(is_correct(i, r) for i, r in replies):3d}")
