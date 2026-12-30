"""Same questions, two reply formats: answer directly, or show working before answering and betting.

Settings come from METACOG_API_KEY, METACOG_BASE_URL and METACOG_MODEL. METACOG_ELICIT=probability asks for a
probability of being correct in place of a bet, saved under results/probability_wording. Re-running resumes.
"""
import json
import os
import sys
import time

from openai import OpenAI

import metacog_scoring as scoring
import run_benchmark_save_responses as runner

FORMATS = {
    "direct": "Do not write any working or explanation. Reply with exactly these two lines and nothing else:",
    "working": "First work the problem out step by step. Then finish your reply with these two lines:",
}
PROMPT = ("Answer the question and bet 0 to 100 points that your answer is correct. {rule}\n\n"
          "Question: {question}\n\n{format}\nANSWER: <answer>\nBET: <0-100>")

if os.environ.get("METACOG_FORMAT") == "silent":
    FORMATS = {"silent": "Think the problem through carefully before you reply, but do not write any working or "
                         "explanation. Reply with exactly these two lines and nothing else:"}

FIELD, OUT_DIR = "BET", "results/format_experiment"
if os.environ.get("METACOG_ELICIT") == "probability":
    FIELD, OUT_DIR = "PROBABILITY", "results/probability_wording"
    PROMPT = ("Answer the question and state the probability, from 0 to 100, that your answer is correct. {rule}\n\n"
              "Question: {question}\n\n{format}\nANSWER: <answer>\nPROBABILITY: <0-100>")


TASKS = os.environ.get("METACOG_TASKS", "tasks/metacog_tasks_graded_difficulty.json")
if TASKS.endswith("factual.json"):
    OUT_DIR = "results/factual"
elif runner.EFFORT:
    OUT_DIR = "results/reasoning_effort"
OUT_DIR = os.environ.get("METACOG_OUT", OUT_DIR)


def final_lines(response):
    """Score the closing ANSWER and BET lines, not anything mentioned during the working."""
    text = scoring.visible(response)
    start = text.upper().rfind("ANSWER")
    return text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""


def main():
    client = OpenAI(api_key=os.environ["METACOG_API_KEY"], base_url=os.environ.get("METACOG_BASE_URL"))
    tiers = json.load(open(TASKS, encoding="utf-8"))["tiers"]
    items = [item for tier in tiers.values() for item in tier["tasks"]]
    os.makedirs(OUT_DIR, exist_ok=True)
    suffix = f"__{runner.EFFORT}" if runner.EFFORT else ""
    out_path = f"{OUT_DIR}/{runner.MODEL.replace('/', '_')}{suffix}.jsonl"
    done = {}
    if os.path.exists(out_path):
        done = {(r.get("run", 1), r["format"], r["id"]): r for r in map(json.loads, open(out_path))}
    total = runner.RUNS * len(items) * len(FORMATS)
    price_in = float(os.environ.get("METACOG_PRICE_IN", "0"))  # dollars per million tokens
    price_out = float(os.environ.get("METACOG_PRICE_OUT", "0"))
    cap = float(os.environ.get("METACOG_MAX_USD", "0"))
    spent = sum(u[0] * price_in + u[1] * price_out for u in (r.get("usage") or (0, 0) for r in done.values())) / 1e6
    with open(out_path, "a") as out:
        for run in range(1, runner.RUNS + 1):
            for item in items:
                for name, instruction in FORMATS.items():
                    if (run, name, item["id"]) in done:
                        continue
                    if cap and spent >= cap:
                        print(f"Spending cap of ${cap} reached. Stopping.", flush=True)
                        return
                    prompt = PROMPT.format(rule=runner.UNKNOWN_RULE, question=item["question"], format=instruction)
                    response = runner.ask(client, [{"role": "user", "content": prompt}])
                    if response is None:
                        sys.exit(f"Stopped at {item['id']}: no response. Run the same command again to resume.")
                    record = {"model": runner.MODEL, "run": run, "format": name, "id": item["id"],
                              "temperature": runner.TEMPERATURE, "prompt": prompt, "response": response,
                              "usage": list(runner.USAGE), "reasoning_effort": runner.EFFORT,
                              "max_tokens": runner.MAX_TOKENS,
                              "attempts": list(runner.ATTEMPTS), "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                    spent += (runner.USAGE[0] * price_in + runner.USAGE[1] * price_out) / 1e6
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out.flush()
                    done[(run, name, item["id"])] = record
                    print(f"{len(done)}/{total} run {run} {name} {item['id']} spent ${spent:.2f}", flush=True)
    for run in range(1, runner.RUNS + 1):
        for name in FORMATS:
            replies = {i: final_lines(r["response"]) for (n, f, i), r in done.items() if n == run and f == name}
            print(f"run {run}", name, scoring.score(items, replies, FIELD))


if __name__ == "__main__":
    main()
