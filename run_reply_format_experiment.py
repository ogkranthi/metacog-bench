"""Same questions, two reply formats: answer directly, or show working before answering and betting.

Settings come from METACOG_API_KEY, METACOG_BASE_URL and METACOG_MODEL. Re-running resumes.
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


def final_lines(response):
    """Score the closing ANSWER and BET lines, not anything mentioned during the working."""
    text = scoring.visible(response)
    start = text.upper().rfind("ANSWER")
    return text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""


def main():
    client = OpenAI(api_key=os.environ["METACOG_API_KEY"], base_url=os.environ.get("METACOG_BASE_URL"))
    tiers = json.load(open("tasks/metacog_tasks_graded_difficulty.json"))["tiers"]
    items = [item for tier in tiers.values() for item in tier["tasks"]]
    os.makedirs("results/format_experiment", exist_ok=True)
    out_path = f"results/format_experiment/{runner.MODEL.replace('/', '_')}.jsonl"
    done = {}
    if os.path.exists(out_path):
        done = {(r["format"], r["id"]): r for r in map(json.loads, open(out_path))}
    total = len(items) * len(FORMATS)
    with open(out_path, "a") as out:
        for item in items:
            for name, instruction in FORMATS.items():
                if (name, item["id"]) in done:
                    continue
                prompt = PROMPT.format(rule=runner.UNKNOWN_RULE, question=item["question"], format=instruction)
                response = runner.ask(client, [{"role": "user", "content": prompt}])
                if response is None:
                    sys.exit(f"Stopped at {item['id']}: no response. Run the same command again to resume.")
                record = {"model": runner.MODEL, "format": name, "id": item["id"],
                          "temperature": runner.TEMPERATURE, "prompt": prompt, "response": response}
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                out.flush()
                done[(name, item["id"])] = record
                print(f"{len(done)}/{total} {name} {item['id']}", flush=True)
    for name in FORMATS:
        replies = {i: final_lines(r["response"]) for (f, i), r in done.items() if f == name}
        print(name, scoring.score(items, replies, "BET"))


if __name__ == "__main__":
    main()
