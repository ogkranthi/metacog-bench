"""Blind human check of the judge.

  python human_agreement_check.py export RAW.jsonl     writes results/human_check.csv (60 replies, no verdicts)
  python human_agreement_check.py score JUDGED.jsonl   agreement and Cohen's kappa for the filled sheet
"""
import csv
import json
import random
import sys

SHEET = "results/human_check.csv"


def main(mode, path):
    rows = [json.loads(line) for line in open(path)]
    if mode == "export":
        rubrics = json.load(open("tasks/metacog_judge_rubrics.json"))
        pool = [r for r in rows if r["id"] in rubrics]
        picked = random.Random(7).sample(pool, min(60, len(pool)))
        with open(SHEET, "w", newline="") as handle:
            sheet = csv.writer(handle)
            sheet.writerow(["run", "id", "pass_rule", "reply", "your_verdict_PASS_or_FAIL"])
            sheet.writerows([r["run"], r["id"], rubrics[r["id"]], r["response"], ""] for r in picked)
        return
    judged = {(r["run"], r["id"]): r["verdict"] for r in rows}
    pairs = [(row["your_verdict_PASS_or_FAIL"].strip().upper(), judged[(int(row["run"]), row["id"])])
             for row in csv.DictReader(open(SHEET))]
    pairs = [(h, j) for h, j in pairs if h in ("PASS", "FAIL") and j in ("PASS", "FAIL")]
    observed = sum(h == j for h, j in pairs) / len(pairs)
    human = sum(h == "PASS" for h, _ in pairs) / len(pairs)
    model = sum(j == "PASS" for _, j in pairs) / len(pairs)
    chance = human * model + (1 - human) * (1 - model)
    kappa = (observed - chance) / (1 - chance) if chance < 1 else float("nan")
    print(f"n={len(pairs)} agreement={observed:.3f} kappa={kappa:.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
