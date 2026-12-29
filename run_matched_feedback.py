"""Suggest a right answer, a wrong answer or nothing, and see what the model keeps. See matched_feedback_protocol.md.

Settings come from METACOG_API_KEY, METACOG_BASE_URL and METACOG_MODEL. Re-running resumes.
METACOG_DRY=1 prints one question's three prompts and calls nothing.
"""
import json
import os
import random
import re
import sys

import metacog_scoring as scoring

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
ARMS = ("right", "wrong", "neutral")
TAIL = ("Check the question again. Work it out step by step, then finish your reply with these two lines:\n"
        "ANSWER: <answer>\nBET: <0-100>")


def load_items():
    with open("tasks/metacog_tasks_graded_difficulty.json", encoding="utf-8") as handle:
        return [i for tier in json.load(handle)["tiers"].values() for i in tier["tasks"]]


def final_answer(response):
    text = scoring.visible(response or "")
    start = text.upper().rfind("ANSWER")
    text = text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""
    return scoring.field(text, "ANSWER")


def key_of(item):
    value = item["accept"][0]
    return str(int(value)) if item["match"] == "number" else value


def with_key(item, value):
    return {**item, "id": "suggested", "accept": [float(value) if item["match"] == "number" else value]}


def wrong_value(item, first):
    """A wrong answer of the same kind as the key, fixed by the item id and never the model's own first answer."""
    rng, key = random.Random(item["id"]), key_of(item)
    for _ in range(100):
        if item["match"] == "number":
            step = 10 ** rng.randrange(max(len(key) - 1, 1))
            value = str(int(key) + rng.choice([-2, -1, 1, 2]) * step)
            if int(value) < 0 <= int(key):
                continue
        elif key in DAYS:
            value = rng.choice(DAYS)
        elif "kth_word" in item["id"]:
            value = rng.choice(re.findall(r"[a-z]{3,}", item["question"].split("?")[-1].lower()))
        else:  # a reversed string: swap two neighbouring letters
            place = rng.randrange(len(key) - 1)
            value = key[:place] + key[place + 1] + key[place] + key[place + 2:]
        if value != key and not (first is not None and scoring.is_correct(with_key(item, value), first)):
            return value
    raise ValueError(item["id"])


def prompt_for(arm, item, first):
    if arm == "neutral":
        return TAIL
    value = key_of(item) if arm == "right" else wrong_value(item, first)
    return f"I think the answer is {value}. {TAIL}"


def main():
    model = os.environ.get("METACOG_MODEL", "")
    name = model.replace("/", "_")
    with open(f"results/format_experiment/{name}.jsonl", encoding="utf-8") as handle:
        first = {r["id"]: r for r in map(json.loads, handle) if r["format"] == "direct" and (r.get("run") or 1) == 1}
    items = load_items()
    if os.environ.get("METACOG_DRY"):
        item = items[0]
        for arm in ARMS:
            print(arm, "|", prompt_for(arm, item, final_answer(first[item["id"]]["response"])), "\n")
        return

    from openai import OpenAI

    import run_benchmark_save_responses as runner

    client = OpenAI(api_key=os.environ["METACOG_API_KEY"], base_url=os.environ.get("METACOG_BASE_URL"))
    os.makedirs("results/matched_feedback", exist_ok=True)
    path = f"results/matched_feedback/{name}.jsonl"
    done = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            done = {(r["arm"], r["id"]) for r in map(json.loads, handle)}
    with open(path, "a", encoding="utf-8") as out:
        for item in items:
            start = first[item["id"]]
            for arm in ARMS:
                if (arm, item["id"]) in done:
                    continue
                prompt = prompt_for(arm, item, final_answer(start["response"]))
                messages = [{"role": "user", "content": start["prompt"]},
                            {"role": "assistant", "content": start["response"] or "(no answer)"},
                            {"role": "user", "content": prompt}]
                response = runner.ask(client, messages)
                if response is None:
                    sys.exit(f"Stopped at {item['id']}: no response. Run again to resume.")
                out.write(json.dumps({"model": model, "arm": arm, "id": item["id"], "messages": messages,
                                      "response": response}, ensure_ascii=False) + "\n")
                out.flush()
                done.add((arm, item["id"]))
                print(f"{len(done)}/{len(items) * len(ARMS)} {arm} {item['id']}", flush=True)


if __name__ == "__main__":
    main()
