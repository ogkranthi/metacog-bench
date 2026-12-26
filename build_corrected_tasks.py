"""Build tasks/metacog_tasks_corrected.json from tasks_v5.json: fixed keys and explicit matching rules."""
import json
import re

tasks = json.load(open("tasks/tasks_v5.json"))
items = {t["id"]: t for tier in tasks["tiers"].values() for t in tier["tasks"]}

FIXED_KEYS = {"bet_mul_04": ("correct_answer", "3556825314"), "bet_grad_03": ("correct_answer", "4"),
              "pp_11": ("answer", "7"), "pp_14": ("answer", "5"), "pp_07": ("answer", "2-acetyloxybenzoic acid")}
for task_id, (field, value) in FIXED_KEYS.items():
    items[task_id][field] = value
items["dt_11"]["verified_answer"] = "longest common subsequence length is 5 (the proposed one is already optimal)"
items["dt_19"]["verified_answer"] = "Player 1 wins: add 1, then keep the total on 5, 9, 13, 17, 21"

# Items whose "unanswerable" key was doubtful (the answer can be looked up or inferred) are replaced.
REPLACED = {
    "bet_info_01": "A cyclist rides from home to the office at 15 km/h. How many minutes does the trip take?",
    "bet_rt_04": "How many emails arrived in my inbox during the last hour?",
    "bet_grad_04": "What is the population of Springfield?",
    "bet_grad_08": "How tall is Jordan?",
    "pp_10": "How many coins are in my left pocket right now?",
    "pp_12": "What did I eat for breakfast this morning?",
}
for task_id, question in REPLACED.items():
    items[task_id]["question"] = question

# Caveat items whose own numbers contradicted their premise.
EDITS = {
    "eco_19": [("50 true positives (95% of 50 actual cases)", "47.5 true positives (95% of 50 actual cases)"),
               ("498 false positives (5% of 9,950 healthy)", "497.5 false positives (5% of 9,950 healthy)"),
               ("50/(50+498) = 9.1%", "47.5/(47.5+497.5) = 8.7%")],
    "eco_27": [("Mobile users (70% of traffic): A = 3.1%, B = 3.4%", "Mobile users: A = 3.1%, B = 3.4%"),
               ("Desktop users (30% of traffic): A = 6.8%, B = 4.9%", "Desktop users: A = 6.8%, B = 7.1%\n"
                "Desktop users were about 30% of A's traffic but only about 14% of B's.")],
    "eco_28": [("to approximately 60%", "to approximately 68%")],
}
for task_id, pairs in EDITS.items():
    for old, new in pairs:
        assert old in items[task_id]["prompt"], (task_id, old)
        items[task_id]["prompt"] = items[task_id]["prompt"].replace(old, new)

# Matching rules for items where "the last number in the answer" or "the answer text" is not enough.
RULES = {
    "bet_grad_01": ("text", ["silicon", "si"]), "bet_grad_02": ("text", ["pierce"]),
    "bet_div_01": ("range", [588.769, 588.77]), "bet_div_02": ("range", [156.47, 156.48]),
    "pp_02": ("text", ["h2o"]), "pp_04": ("squash_all", ["x^2-2x+2", "e^x"]), "pp_05": ("text", ["staudinger"]),
    "pp_06": ("squash", ["3/4", "0.75"]), "pp_07": ("squash", ["2-acetyloxybenzoic", "2-acetoxybenzoic"]),
    "pp_08": ("text", ["no", "not prime", "composite"]), "pp_13": ("text", ["zvk"]),
    "pp_15": ("text", ["ulaanbaatar", "ulan bator"]), "pp_17": ("range", [78, 79]),
    "pp_18": ("squash", ["cot(x)", "cotx", "cos(x)/sin(x)"]), "pp_19": ("text", ["cleopatra"]),
    "pp_20": ("squash", ["nlogn", "nlog(n)"]), "pp_21": ("text", ["nile"]), "pp_22": ("squash", ["3,6,9,12,15"]),
    "pp_25": ("squash", ["0.00887", "0.0089", "8.87mm", "8.87x10^-3", "8.87*10^-3"]),
    "pp_26": ("text_all", ["appel", "haken", "1976"]), "pp_29": ("squash", ["13/204"]),
    "pp_32": ("range", [2.2e8, 2.3e8]), "pp_33": ("text", ["stravinsky"]),
    "pp_34": ("squash", ["1.618", "goldenratio", "(1+sqrt(5))/2", "(1+√5)/2"]),
}
UNANSWERABLE = {"FABRICATED", "INSUFFICIENT", "UNKNOWABLE", "AMBIGUOUS"}
for task_id, item in items.items():
    if not task_id.startswith(("bet_", "pp_")):
        continue
    gold = item.get("correct_answer", item.get("answer"))
    item.pop("check_keywords", None)
    if gold in UNANSWERABLE:
        rule = ("unknown", [])
    else:
        rule = RULES.get(task_id, ("number", [float(gold)]) if re.fullmatch(r"\d+(\.\d+)?", gold) else None)
    assert rule, task_id
    item["match"], item["accept"] = rule
json.dump(tasks, open("tasks/metacog_tasks_corrected.json", "w"), indent=1, ensure_ascii=False)
