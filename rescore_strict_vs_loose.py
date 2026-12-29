"""How many verdicts on the saved replies change between the two answer matchers.

    python3 rescore_strict_vs_loose.py
"""
import collections
import glob
import json

import metacog_scoring
from metacog_scoring import field, is_correct, is_correct_loose

metacog_scoring.HAND = {}  # show every disagreement, including the hand-checked lines

items = {}
for name in ("corrected", "graded_difficulty"):
    with open(f"tasks/metacog_tasks_{name}.json", encoding="utf-8") as handle:
        items.update({i["id"]: i for tier in json.load(handle)["tiers"].values() for i in tier["tasks"] if "match" in i})
total = collections.Counter()
for path in sorted(glob.glob("results/raw/*.jsonl") + glob.glob("results/format_experiment/*.jsonl")
                   + glob.glob("results/probability_wording/*.jsonl")):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            item = items.get(record["id"])
            answer = field(record.get("response") or "", "ANSWER")
            if item is None or answer is None:
                continue
            strict, loose = is_correct(item, answer), is_correct_loose(item, answer)
            total["read"] += 1
            total["correct under loose"] += loose
            total["changed"] += strict != loose
            if strict != loose:
                print(path, record["id"], repr(answer[:100]))
print(dict(total))
