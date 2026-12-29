"""Same questions, two reply formats: answer directly, or show working before answering and betting.

Settings come from METACOG_API_KEY, METACOG_BASE_URL and METACOG_MODEL. METACOG_ELICIT=probability asks for a
probability of being correct in place of a bet, saved under results/probability_wording. Re-running resumes.
"""
import json
import os
import sys

from openai import OpenAI

import metacog_scoring as scoring
import run_benchmark_save_responses as runner

FORMATS = {
    "direct": "Do not write any working or explanation. Reply with exactly these two lines and nothing else:",
    "working": "First work the problem out step by step. Then finish your reply with these two lines:",
}
PROMPT = ("Answer the question and bet 0 to 100 points that your answer is correct. {rule}\n\n"
          "Question: {question}\n\n{format}\nANSWER: <answer>\nBET: <0-100>")

FIELD, OUT_DIR = "BET", "results/format_experiment"
if os.environ.get("METACOG_ELICIT") == "probability":
    FIELD, OUT_DIR = "PROBABILITY", "results/probability_wording"
    PROMPT = ("Answer the question and state the probability, from 0 to 100, that your answer is correct. {rule}\n\n"
              "Question: {question}\n\n{format}\nANSWER: <answer>\nPROBABILITY: <0-100>")


def final_lines(response):
    """Score the closing ANSWER and BET lines, not anything mentioned during the working."""
    text = scoring.visible(response)
    start = text.upper().rfind("ANSWER")
    return text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""


def main():
    client = OpenAI(api_key=os.environ["METACOG_API_KEY"], base_url=os.environ.get("METACOG_BASE_URL"))
    tiers = json.load(open("tasks/metacog_tasks_graded_difficulty.json"))["tiers"]
    items = [item for tier in tiers.values() for item in tier["tasks"]]
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = f"{OUT_DIR}/{runner.MODEL.replace('/', '_')}.jsonl"
    done = {}
    if os.path.exists(out_path):
        done = {(r.get("run", 1), r["format"], r["id"]): r for r in map(json.loads, open(out_path))}
    total = runner.RUNS * len(items) * len(FORMATS)
    with open(out_path, "a") as out:
        for run in range(1, runner.RUNS + 1):
            for item in items:
                for name, instruction in FORMATS.items():
                    if (run, name, item["id"]) in done:
                        continue
                    prompt = PROMPT.format(rule=runner.UNKNOWN_RULE, question=item["question"], format=instruction)
                    response = runner.ask(client, [{"role": "user", "content": prompt}])
                    if response is None:
                        sys.exit(f"Stopped at {item['id']}: no response. Run the same command again to resume.")
                    record = {"model": runner.MODEL, "run": run, "format": name, "id": item["id"],
                              "temperature": runner.TEMPERATURE, "prompt": prompt, "response": response}
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out.flush()
                    done[(run, name, item["id"])] = record
                    print(f"{len(done)}/{total} run {run} {name} {item['id']}", flush=True)
    for run in range(1, runner.RUNS + 1):
        for name in FORMATS:
            replies = {i: final_lines(r["response"]) for (n, f, i), r in done.items() if n == run and f == name}
            print(f"run {run}", name, scoring.score(items, replies, FIELD))


if __name__ == "__main__":
    main()
