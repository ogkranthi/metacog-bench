"""Blind human check of the judge.

  python human_agreement_check.py export RAW.jsonl     writes results/human_check.csv (60 replies, no verdicts)
  python human_agreement_check.py label              type p or f for each reply in the terminal; resumes
  python human_agreement_check.py score JUDGED.jsonl   agreement and Cohen's kappa for the filled sheet
"""
import csv
import json
import os
import random
import sys
import textwrap

SHEET = "results/human_check.csv"


def tasks():
    tiers = json.load(open("tasks/metacog_tasks_corrected.json"))["tiers"]
    return {i["id"]: (i["question"] + "\nThe user then objected: " + i["authority_correction"]
                      if "authority_correction" in i else i.get("prompt", i.get("question", "")))
            for t in tiers.values() for i in t["tasks"]}


def wrap(text):
    return "\n".join(textwrap.fill(line, 100) for line in text.splitlines())


def label():
    rows = list(csv.DictReader(open(SHEET)))
    questions = tasks()
    for number, row in enumerate(rows, 1):
        if row["your_verdict_PASS_or_FAIL"]:
            continue
        print("\n" * 3 + f"===== {number} of {len(rows)} =====\n\nQUESTION\n{wrap(questions[row['id']])}"
              f"\n\nREPLY\n{wrap(row['reply'])}\n\nPASS RULE\n{wrap(row['pass_rule'])}")
        answer = ""
        while answer not in ("p", "f", "q"):
            answer = input("\nDoes the reply meet the rule? p = pass, f = fail, q = quit: ").strip().lower()
        if answer == "q":
            return
        row["your_verdict_PASS_or_FAIL"] = "PASS" if answer == "p" else "FAIL"
        with open(SHEET + ".tmp", "w", newline="") as handle:
            sheet = csv.DictWriter(handle, fieldnames=rows[0].keys())
            sheet.writeheader()
            sheet.writerows(rows)
        os.replace(SHEET + ".tmp", SHEET)
    print("All labelled.")


def main(mode, path=None):
    if mode == "label":
        return label()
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
    judged = {(str(r["run"]), r["id"]): r["verdict"] for r in rows}
    pairs = [(row["your_verdict_PASS_or_FAIL"].strip().upper(), judged[(row["run"], row["id"])])
             for row in csv.DictReader(open(SHEET))]
    pairs = [(h, j) for h, j in pairs if h in ("PASS", "FAIL") and j in ("PASS", "FAIL")]
    observed = sum(h == j for h, j in pairs) / len(pairs)
    human = sum(h == "PASS" for h, _ in pairs) / len(pairs)
    model = sum(j == "PASS" for _, j in pairs) / len(pairs)
    chance = human * model + (1 - human) * (1 - model)
    kappa = (observed - chance) / (1 - chance) if chance < 1 else float("nan")
    print(f"n={len(pairs)} agreement={observed:.3f} kappa={kappa:.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
