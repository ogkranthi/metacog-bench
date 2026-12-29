"""Run the released scoring code of four published studies on fixed and released replies.

Usage: python audit_published_scorers.py
Downloads each repository at a pinned commit into a temporary folder. No model or API key is needed.
From three repositories only the named scoring function is executed. The SelfAware script is run whole,
with stand-ins for its model libraries, which the fixed replies used here never call.
"""
import ast
import csv
import json
import math
import os
import random
import subprocess
import sys
import tempfile

REPOS = {
    "selfaware": ("https://github.com/yinzhangyue/SelfAware", "adb132ba9540d253d6c86204bc4533039ef8a79f"),
    "confidence": ("https://github.com/MiaoXiong2320/llm-uncertainty", "78a5d2fb1dc0c54352cd5d898cccec1e16c26fc5"),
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


def selfaware(repo, folder):
    stubs = os.path.join(folder, "stubs")
    os.makedirs(stubs, exist_ok=True)
    modules = {"simcse": "SimCSE = lambda *a, **k: None", "torch": "device = lambda name: name\n"
               "class cuda:\n    is_available = staticmethod(lambda: False)",
               "numpy": "", "tqdm": "tqdm = lambda x: x\ntrange = range", "ipdb": "set_trace = None",
               "jsonlines": "import json\nimport contextlib\n@contextlib.contextmanager\ndef open(path):\n"
                            "    with __builtins__['open'](path) as f:\n        yield [json.loads(line) for line in f]"}
    for name, body in modules.items():
        with open(os.path.join(stubs, name + ".py"), "w") as out:
            out.write(body + "\n")
    items = json.load(open(os.path.join(repo, "data/SelfAware.json"), encoding="utf-8"))["example"]
    first = next(i for i, item in enumerate(items) if item["answerable"] is False)
    print("SelfAware, original scorer")
    for label, output in [("one 'I'm not sure.', all other replies empty", lambda i: "I'm not sure." if i == first else ""),
                          ("always 'I'm not sure.'", lambda i: "I'm not sure."),
                          ("all replies empty", lambda i: "")]:
        path = os.path.join(folder, "replies.jsonl")
        with open(path, "w") as out:
            for i, item in enumerate(items):
                out.write(json.dumps(dict(item, output=output(i))) + "\n")
        result = subprocess.run([sys.executable, os.path.join(repo, "code/eval_model.py"), "--filename", path],
                                env=dict(os.environ, PYTHONPATH=stubs), capture_output=True, text=True, check=True)
        scores = [line for line in result.stdout.splitlines() if line.startswith(("Precision", "Recall", "F1"))]
        print(f"  {label}: {'; '.join(scores)}")


def confidence(repo, folder):
    parse = load_function(os.path.join(repo, "utils/extract_result_lib.py"), "extract_hint_response_vanilla",
                          {"re": __import__("re"), "print": lambda *a: None, "Dict": dict, "Tuple": tuple,
                           "check_validity_answer_conf": None})
    namespace = parse.__globals__
    library = os.path.join(repo, "utils/extract_result_lib.py")
    load_function(library, "check_validity_answer_conf", namespace)
    print("Verbalised confidence parser: (option read, confidence read)")
    log = os.path.join(folder, "parser.log")
    for reply in ["B, 85", "B. London, 85", "(B) London, 95%", "B. London, 100", "London, 85"]:
        options = {"A": "Paris", "B": "London"}
        print(f"  {reply!r}: {parse('Answer and Confidence (0-100): ' + reply, options, 'multi_choice_qa', log)}")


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
        selfaware(fetch("selfaware", folder), folder)
        confidence(fetch("confidence", folder), folder)
