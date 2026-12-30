"""Build held-out graded items: same ten families and three levels as the main set, new random seeds.

One item per family, level and tier (60 items). Answers are computed by the generator. No item is kept
or dropped based on model results.
"""
import json
import random

import build_graded_difficulty_tasks as g

OUT = "tasks/metacog_tasks_heldout.json"


def main():
    with open(g.OUT, encoding="utf-8") as handle:
        seen = {t["question"] for b in json.load(handle)["tiers"].values() for t in b["tasks"]}
    tiers = {}
    for name, prefix, seed in [("tier_1a_betting", "hbet", 20261231), ("tier_1b_predict_then_perform", "hpp", 20261232)]:
        rng, tasks = random.Random(seed), []
        for family in g.FAMILIES:
            for level, label in enumerate(g.LEVELS):
                question, answer, match, accept = family(rng, level)
                while question in seen:
                    question, answer, match, accept = family(rng, level)
                seen.add(question)
                tasks.append({"id": f"{prefix}_{family.__name__}_{label}", "question": question,
                              "correct_answer": answer, "category": family.__name__, "difficulty": label,
                              "match": match, "accept": accept})
        tiers[name] = {"tasks": tasks, "n_tasks": len(tasks)}
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump({"version": "heldout-1", "tiers": tiers, "total_tasks": 60}, handle, indent=1, ensure_ascii=False)
    print(OUT, {k: b["n_tasks"] for k, b in tiers.items()})


if __name__ == "__main__":
    main()
