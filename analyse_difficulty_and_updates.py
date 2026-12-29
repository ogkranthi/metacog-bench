"""Does accuracy follow the difficulty labels, and does confidence move after answering when the answer is wrong?

    python3 analyse_difficulty_and_updates.py
"""
import collections
import glob
import json

from metacog_scoring import confidence, field, is_correct
from run_matched_feedback import final_answer, load_items

items = {i["id"]: i for i in load_items()}
print("accuracy by author difficulty label, reply-format test, first run (unreadable counts as wrong)")
for path in sorted(glob.glob("results/format_experiment/*.jsonl")):
    hits, n = collections.Counter(), collections.Counter()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            r = json.loads(line)
            if (r.get("run") or 1) != 1:
                continue
            item, answer = items[r["id"]], final_answer(r.get("response"))
            key = (r["format"], item["difficulty"])
            n[key] += 1
            hits[key] += answer is not None and is_correct(item, answer)
    if len(n) == 6 and min(n.values()) == 40:
        print(path.split("/")[-1][:-6], {f"{f} {d}": hits[f, d] for f in ("direct", "working") for d in ("easy", "medium", "hard")})

print("\npredict then perform: change from the confidence before answering to the confidence after")
for path in sorted(glob.glob("results/raw/*__metacog_tasks_graded_difficulty.jsonl")):
    change = collections.defaultdict(list)
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            r = json.loads(line)
            item = items.get(r["id"])
            if item is None or not r["id"].startswith("gpp_"):
                continue
            text = r.get("response") or ""
            answer, before, after = field(text, "ANSWER"), confidence(text, "PRE_CONFIDENCE"), confidence(text, "POST_CONFIDENCE")
            if None in (answer, before, after):
                continue
            change[is_correct(item, answer)].append(after - before)
    for ok in (True, False):
        v = change[ok]
        if v:
            print(path.split("/")[-1].split("__")[0], "right" if ok else "wrong", "n", len(v),
                  "lowered", sum(x < 0 for x in v), "raised", sum(x > 0 for x in v), "mean change", round(100 * sum(v) / len(v), 1))
