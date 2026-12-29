"""Strict against contains-the-key matching on replies collected after the accepted forms were fixed.

    python3 heldout_scorer_check.py

The matching rules and the accepted-form files were committed (561d689) before any reply read here existed:
the matched-feedback replies and the replies of the models added for breadth.
Every disagreement is printed so it can be read.
"""
import collections
import glob
import json

from metacog_scoring import is_correct, is_correct_loose
from run_matched_feedback import final_answer, load_items

LATER = ("qwen_qwen4-35b-a3b", "moonshotai_kimi-k3.1-pro", "minimaxai_minimax-m3.1-flash", "google_gemma-3-12b-it")
items = {i["id"]: i for i in load_items()}
paths = sorted(glob.glob("results/matched_feedback/*.jsonl"))
paths += [p for p in sorted(glob.glob("results/format_experiment/*.jsonl")) if any(m in p for m in LATER)]
total = collections.Counter()
for path in paths:
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            item, answer = items.get(record["id"]), final_answer(record.get("response"))
            total["replies"] += 1
            if item is None or answer is None:
                total["no answer line"] += 1
                continue
            strict, loose = is_correct(item, answer), is_correct_loose(item, answer)
            total["read"] += 1
            total["correct under strict"] += strict
            total["correct under loose only"] += loose and not strict
            total["correct under strict only"] += strict and not loose
            if strict != loose:
                print(path.split("/")[-1], record.get("arm") or record.get("format"), record["id"],
                      "key", item["correct_answer"], "line", repr(answer[:160]))
print(dict(total))
