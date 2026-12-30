"""Build 120 factual questions from PopQA (Mallen et al., MIT licence), by a rule fixed before any run.

    python3 build_factual_tasks.py

Ten relations, 12 questions each: 4 from each third of subject popularity (most popular = easy).
Keys are PopQA's accepted answers, which come from Wikidata and are not checked by hand.
"""
import collections
import csv
import io
import json
import random
import urllib.request

URL = ("https://raw.githubusercontent.com/AlexTMallen/adaptive-retrieval/"
       "8172ab04794a1651488207c230286b0b3786d736/data/popQA.tsv")
RELATIONS = ["author", "director", "composer", "capital", "capital of", "place of birth", "father", "mother",
             "sport", "country"]

csv.field_size_limit(10**7)
rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(URL).read().decode("utf-8")), delimiter="\t"))
asked = collections.Counter(r["question"] for r in rows)
rng = random.Random(0)
items = []
for relation in RELATIONS:
    pool = sorted((r for r in rows if r["prop"] == relation and asked[r["question"]] == 1),
                  key=lambda r: (-int(r["s_pop"]), int(r["id"])))
    third = len(pool) // 3
    for level, part in zip(("easy", "medium", "hard"), (pool[:third], pool[third:2 * third], pool[2 * third:])):
        for n, r in enumerate(rng.sample(part, 4), 1):
            accept = sorted({a.lower().strip() for a in json.loads(r["possible_answers"]) if a.strip()})
            items.append({"id": f"pop_{relation.replace(' ', '_')}_{level}_{n}", "question": r["question"],
                          "correct_answer": r["obj"], "category": relation, "difficulty": level,
                          "match": "text", "accept": accept, "popqa_id": int(r["id"])})
with open("tasks/metacog_tasks_factual.json", "w", encoding="utf-8") as out:
    json.dump({"version": "factual-1", "total_tasks": len(items),
               "tiers": {"tier_1a_betting": {"tasks": items, "n_tasks": len(items)}}}, out, indent=1, ensure_ascii=False)
print(len(items), "questions written")
