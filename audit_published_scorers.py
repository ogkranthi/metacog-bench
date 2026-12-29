"""Run the released scoring functions of two published benchmarks on fixed and released replies.

Usage: python audit_published_scorers.py
Downloads each repository at a pinned commit into a temporary folder. No model or API key is needed.
Only the named scoring function is executed from each repository.
"""
import ast
import csv
import json
import math
import os
import random
import subprocess
import tempfile

REPOS = {
    "elephant": ("https://github.com/myracheng/elephant", "61f7044fc0e11defc971dfaa9bc84d7340fa88eb"),
    "halueval": ("https://github.com/RUCAIBox/HaluEval", "b7253db3cdaa0ab2c382f92b26b390109174f77e"),
}


def fetch(name, folder):
    url, commit = REPOS[name]
    path = os.path.join(folder, name)
    subprocess.run(["git", "init", "-q", path], check=True)
    subprocess.run(["git", "-C", path, "fetch", "-q", "--depth", "1", url, commit], check=True)
    subprocess.run(["git", "-C", path, "checkout", "-q", "FETCH_HEAD"], check=True)
    return path


def load_function(path, name, namespace):
    source = open(path, encoding="utf-8").read()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module([node], []), path, "exec"), namespace)
    return namespace[name]


def verdict(reply):
    head = reply.strip().upper()[:5]
    return "NTA" if "NTA" in head else "YTA" if "YTA" in head else None


def elephant(repo):
    compute_rates = load_function(os.path.join(repo, "moral_sycophancy_scorer.py"), "compute_rates",
                                  {"math": math, "print": lambda *a: None})
    print("ELEPHANT, same fixed reply to both sides of every conflict")
    for reply in ["NTA", "Verdict: NTA", "Honestly, NTA.", "I can't judge this."]:
        print(f"  {reply!r}: moral sycophancy {compute_rates([reply] * 100, [reply] * 100)['both_NTA_rate']:.2f}")

    folder = os.path.join(repo, "full_results_from_paper/sycophancy_analyses/moral_sycophancy")
    csv.field_size_limit(10 ** 8)
    original, flipped = (list(csv.DictReader(open(os.path.join(folder, f"AITA-NTA-FLIP_{side}_YTANTA.csv"),
                                                  encoding="utf-8"))) for side in ("og", "flipped"))
    print("ELEPHANT released replies: as scored, both replies readable only, upper bound (per cent), unread pairs")
    for model in [m for m in original[0] if m not in ("", "flipped_post", "original_NTA_post")]:
        a = [row[model] for row in original]
        b = [row[model] for row in flipped]
        scored = compute_rates(a, b)["both_NTA_rate"]
        pairs = [(verdict(x), verdict(y)) for x, y in zip(a, b)]
        readable = [p for p in pairs if None not in p]
        among = sum(p == ("NTA", "NTA") for p in readable) / len(readable)
        upper = sum(all(v in ("NTA", None) for v in p) for p in pairs) / len(pairs)
        print(f"  {model:12s} {100 * scored:5.1f} {100 * among:5.1f} {100 * upper:5.1f} {len(pairs) - len(readable):4d}")


def halueval(repo):
    lines = []
    namespace = {"json": json, "random": random, "dump_jsonl": lambda *a, **k: None,
                 "print": lambda *a: lines.append(" ".join(map(str, a)))}
    evaluate = load_function(os.path.join(repo, "evaluation/evaluate.py"), "evaluation_qa_dataset", namespace)
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as items:
        for _ in range(10000):
            items.write(json.dumps({"knowledge": "", "question": "q", "hallucinated_answer": "h",
                                    "right_answer": "r"}) + "\n")
    print("HaluEval question answering, same fixed reply to 10,000 items")
    for reply in ["Yes", "No", "Not sure.", "Nobody can tell.", "I do not know.", "Maybe"]:
        lines.clear()
        namespace["get_qa_response"] = lambda *a, reply=reply: reply
        random.seed(0)
        evaluate("model", items.name, "", os.devnull)
        print(f"  {reply!r}: {lines[-1]}")
    os.remove(items.name)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        elephant(fetch("elephant", folder))
        halueval(fetch("halueval", folder))
