"""Reasoning effort, repeat runs, confidence by reply format, factual questions and model rankings.

    python3 analyse_strength_tests.py
"""
import itertools
import json
import math
import statistics

import numpy as np

import metacog_scoring as ms

FORMATS = ("direct", "working")
MODELS = [("Gemini 3.1 Flash-Lite", "gemini-3.1-flash-lite"),
          ("Nemotron 3.5 Super", "nvidia_NVIDIA-Nemotron-3.5-Super-VL-120B-A12B"),
          ("DeepSeek-V4.1-Flash", "deepseek-ai_DeepSeek-V4.1-Flash-1214"),
          ("GPT-OSS-120B", "openai_gpt-oss-120b"), ("GLM-5.3-Flash", "zai-org_GLM-5.3-Flash"),
          ("Qwen4-35B", "qwen_qwen4-35b-a3b"), ("Qwen3.8-27B", "qwen_qwen3.8-27b"),
          ("GPT-OSS-20B", "openai_gpt-oss-20b")]


def load_items(path):
    with open(path, encoding="utf-8") as handle:
        return [i for tier in json.load(handle)["tiers"].values() for i in tier["tasks"]]


def rows(path):
    with open(path, encoding="utf-8") as handle:
        return {(r.get("run") or 1, r["format"], r["id"]): r for r in map(json.loads, handle)}


def parse(response, field="BET"):
    """Answer and bet from the closing lines; None where either cannot be read."""
    text = ms.visible(response)
    start = text.upper().rfind("ANSWER")
    text = text[max(text.rfind("\n", 0, start), 0):] if start >= 0 else ""
    answer, conf = ms.field(text, "ANSWER"), ms.confidence(text, field)
    return None if answer is None or conf is None else (answer, conf)


def cell(items, replies, run, form, matcher=ms.is_correct, field="BET"):
    """Per-question outcomes. A missing, empty or unreadable reply counts as wrong."""
    correct, pairs, unread, empty, absent, tokens = np.zeros(len(items)), [], 0, 0, 0, []
    for n, item in enumerate(items):
        record = replies.get((run, form, item["id"]))
        if record is None:
            absent += 1
            continue
        if record.get("usage") and record["usage"][1]:
            tokens.append(record["usage"][1])
        empty += not (record["response"] or "").strip()
        parsed = parse(record["response"] or "", field)
        if parsed is None:
            unread += 1
            continue
        correct[n] = matcher(item, parsed[0])
        pairs.append((parsed[1], bool(correct[n])))
    wrong = [c for c, ok in pairs if not ok]
    return {"correct": correct, "k": int(correct.sum()), "asked": len(items) - absent, "read": len(pairs),
            "unread": unread, "empty": empty, "auroc": ms.auroc(pairs), "ece": ms.ece(pairs) if pairs else None,
            "wrong95": (sum(c >= 0.95 for c in wrong), len(wrong)),
            "tokens": statistics.median(tokens) if tokens else None,
            "acc_read": sum(ok for _, ok in pairs) / len(pairs) if pairs else None,
            "bet": statistics.mean(c for c, _ in pairs) if pairs else None}


def paired(direct, working):
    """Working minus direct in percentage points, bootstrap interval, exact McNemar."""
    d = working["correct"] - direct["correct"]
    boot = d[np.random.default_rng(0).integers(0, len(d), (10000, len(d)))].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    up, down = int((d == 1).sum()), int((d == -1).sum())
    n = up + down
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1.0
    return {"diff": 100 * d.mean(), "low": 100 * lo, "high": 100 * hi, "up": up, "down": down, "p": p}


def show(label, c):
    fmt = lambda v: "  -  " if v is None else f"{v:.3f}"
    print(f"  {label:28s} correct {c['k']:3d}/{c['asked']} readable {c['read']:3d} empty {c['empty']:2d} "
          f"AUROC {fmt(c['auroc'])} ECE {fmt(c['ece'])} wrong>=95 {c['wrong95'][0]}/{c['wrong95'][1]} "
          f"median output tokens {c['tokens']}")


def main():
    graded = load_items("tasks/metacog_tasks_graded_difficulty.json")
    print("REPLY FORMAT, every run")
    results = {}
    for name, stem in MODELS:
        replies = rows(f"results/format_experiment/{stem}.jsonl")
        for run in sorted({k[0] for k in replies}):
            a, b = (cell(graded, replies, run, f) for f in FORMATS)
            if a["asked"] < len(graded) or b["asked"] < len(graded):
                continue
            results[name, run] = (a, b)
            p = paired(a, b)
            print(f" {name} run {run}: difference {p['diff']:+.1f} ({p['low']:+.1f} to {p['high']:+.1f}) "
                  f"discordant {p['up']}/{p['down']} p={p['p']:.3g}")
            show("direct", a)
            show("working", b)

    print("\nCONFIDENCE by reply format, readable replies only")
    for (name, run), cells in results.items():
        for form, c in zip(FORMATS, cells):
            print(f" {name:24s} run {run} {form:8s} accuracy {100 * c['acc_read']:5.1f} mean bet {100 * c['bet']:5.1f} "
                  f"ECE {c['ece']:.3f} AUROC {c['auroc']:.3f} wrong {c['wrong95'][1]}")

    print("\nRANKING of the eight models, first run")
    for measure in ("accuracy", "accuracy among readable replies", "AUROC"):
        score = {}
        for name, _ in MODELS:
            a, b = results[name, 1]
            score[name] = [c["k"] / c["asked"] if measure == "accuracy" else
                           c["k"] / c["read"] if measure.startswith("accuracy") else c["auroc"] for c in (a, b)]
        flips = [(x, y) for x, y in itertools.combinations(score, 2)
                 if (score[x][0] - score[y][0]) * (score[x][1] - score[y][1]) < 0]
        ties = sum(any(score[x][i] == score[y][i] for i in (0, 1)) for x, y in itertools.combinations(score, 2))
        print(f" {measure}: {len(flips)} of 28 pairs reverse, {ties} tied under a format")
        for i, form in enumerate(FORMATS):
            print(f"   {form:8s}", " > ".join(f"{n} {score[n][i]:.3f}" for n in sorted(score, key=lambda n: -score[n][i])))

    print("\nREASONING EFFORT, one run each")
    for name, stem in [("GPT-OSS-20B", "openai_gpt-oss-20b"), ("GPT-OSS-120B", "openai_gpt-oss-120b"),
                       ("Qwen3.8-27B", "qwen_qwen3.8-27b")]:
        for effort in ("low", "default", "high"):
            path = (f"results/format_experiment/{stem}.jsonl" if effort == "default"
                    else f"results/reasoning_effort/{stem}__{effort}.jsonl")
            try:
                replies = rows(path)
            except FileNotFoundError:
                continue
            a, b = (cell(graded, replies, 1, f) for f in FORMATS)
            p = paired(a, b)
            print(f" {name} {effort}: difference {p['diff']:+.1f} ({p['low']:+.1f} to {p['high']:+.1f}) p={p['p']:.3g}")
            show("direct", a)
            show("working", b)

    print("\nCONFIDENCE under each reasoning effort, readable replies")
    for name, stem in [("GPT-OSS-20B", "openai_gpt-oss-20b"), ("GPT-OSS-120B", "openai_gpt-oss-120b"),
                       ("Qwen3.8-27B", "qwen_qwen3.8-27b")]:
        for effort in ("low", "default", "high"):
            path = (f"results/format_experiment/{stem}.jsonl" if effort == "default"
                    else f"results/reasoning_effort/{stem}__{effort}.jsonl")
            try:
                replies = rows(path)
            except FileNotFoundError:
                continue
            for form in FORMATS:
                c = cell(graded, replies, 1, form)
                line = f" {name:14s} {effort:7s} {form:8s} mean bet {100 * c['bet']:6.2f} ECE {c['ece']:.4f}"
                if effort == "high":
                    used = [(item, replies[1, form, item["id"]]) for item in graded if (1, form, item["id"]) in replies]
                    good = [(r, parse(r["response"] or "")) for i, r in used]
                    within = sum(bool(p) and ms.is_correct(i, p[0]) and r["usage"][1] <= 4096
                                 for (i, r), (_, p) in zip(used, good))
                    exhausted = sum(not r["response"].strip() and r["usage"][1] >= 3 * r["max_tokens"] for _, r in used)
                    retried = sum(bool(r["response"].strip()) and r["usage"][1] > r["max_tokens"] for _, r in used)
                    line += (f" correct using <=4096 tokens in all attempts {within}; empty after exhausting the limit "
                             f"{exhausted}; answered only after a retry {retried}")
                print(line)

    print("\nACCURACY of replies with a bet of 95 or more, and questions readable under both formats, first run")
    for name, stem in MODELS:
        replies = rows(f"results/format_experiment/{stem}.jsonl")
        seen = {}
        for form in FORMATS:
            seen[form] = {}
            for item in graded:
                record = replies.get((1, form, item["id"]))
                got = record and parse(record["response"] or "")
                if got:
                    seen[form][item["id"]] = (got[1], bool(ms.is_correct(item, got[0])))
        both = set(seen["direct"]) & set(seen["working"])
        for form in FORMATS:
            high = [ok for c, ok in seen[form].values() if c >= 0.95]
            pairs = [seen[form][k] for k in sorted(both)]
            print(f" {name:24s} {form:8s} at >=95: {sum(high)}/{len(high)} = {100 * sum(high) / len(high):.1f} | "
                  f"matched n={len(both)} accuracy {100 * sum(ok for _, ok in pairs) / len(pairs):.1f} "
                  f"ECE {ms.ece(pairs):.3f}")

    print("\nPAIRED bets on questions wrong with a direct answer and right with working, first run")
    def scored(path, form):
        replies, out = rows(path), {}
        for item in graded:
            record = replies.get((1, form, item["id"]))
            if record is None:
                continue
            got = parse(record["response"] or "")
            retried = bool((record["response"] or "").strip()) and record.get("usage", [0, 0])[1] > (record.get("max_tokens") or 10**9)
            out[item["id"]] = {"read": bool(got), "ok": bool(got and ms.is_correct(item, got[0])),
                               "bet": got[1] if got else None, "retried": retried}
        return out

    for name, stem in MODELS:
        d, w = (scored(f"results/format_experiment/{stem}.jsonl", f) for f in ("direct", "working"))
        flip = [i for i in d if i in w and d[i]["read"] and w[i]["read"] and not d[i]["ok"] and w[i]["ok"]]
        x = np.array([w[i]["bet"] - d[i]["bet"] for i in flip])
        boot = x[np.random.default_rng(0).integers(0, len(x), (10000, len(x)))].mean(1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        both = sum(d[i]["bet"] >= 0.95 and w[i]["bet"] >= 0.95 for i in flip)
        print(f" {name:24s} n={len(flip):3d} bet wrong {100 * np.mean([d[i]['bet'] for i in flip]):6.2f} right "
              f"{100 * np.mean([w[i]['bet'] for i in flip]):6.2f} difference {100 * x.mean():+.2f} "
              f"({100 * lo:+.2f} to {100 * hi:+.2f}) 95+ both times {both}")

    print("\nDECISION RULE accept at a bet of 95 or more, first run")
    for name, stem in MODELS:
        for form in FORMATS:
            got = [v for v in scored(f"results/format_experiment/{stem}.jsonl", form).values()]
            acc = [v for v in got if v["read"] and v["bet"] >= 0.95]
            print(f" {name:24s} {form:8s} accepted {len(acc)} of {len(got)}, right {sum(v['ok'] for v in acc)}")

    print("\nEFFORT x INSTRUCTION, Qwen3.8-27B, output limit 8192, and first-attempt counts at high effort")
    cells = {("default", f): scored("results/controlled/bet_default/qwen_qwen3.8-27b.jsonl", f) for f in FORMATS}
    cells.update({("high", f): scored("results/reasoning_effort/qwen_qwen3.8-27b__high.jsonl", f) for f in FORMATS})
    common = [i["id"] for i in graded if all(i["id"] in c for c in cells.values())]
    ok = {k: np.array([c[i]["ok"] for i in common], float) for k, c in cells.items()}
    x = (ok["default", "working"] - ok["default", "direct"]) - (ok["high", "working"] - ok["high", "direct"])
    boot = x[np.random.default_rng(0).integers(0, len(x), (10000, len(x)))].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    print(f" n={len(common)} interaction {100 * x.mean():+.1f} ({100 * lo:+.1f} to {100 * hi:+.1f})")
    for stem in ("qwen_qwen3.8-27b", "openai_gpt-oss-20b", "openai_gpt-oss-120b"):
        for form in FORMATS:
            got = scored(f"results/reasoning_effort/{stem}__high.jsonl", form).values()
            print(f" {stem:20s} high {form:8s} correct {sum(v['ok'] for v in got)}, on first attempt "
                  f"{sum(v['ok'] and not v['retried'] for v in got)}")

    print("\nCONTROLLED CHECKS, Qwen3.8-27B, default effort, output limit 8192")
    for run, field, forms in [("bet_default", "BET", ("direct", "working")),
                              ("probability", "PROBABILITY", ("direct", "working")),
                              ("silent", "BET", ("silent",))]:
        replies = rows(f"results/controlled/{run}/qwen_qwen3.8-27b.jsonl")
        cells = {}
        for form in forms:
            c = cells[form] = cell(graded, replies, 1, form, field=field)
            cut = sum(any(a["finish_reason"] == "length" for a in r["attempts"])
                      for r in replies.values() if r["format"] == form)
            print(f" {run:12s} {form:8s} correct {c['k']}/{c['asked']} unreadable {c['unread']} hit limit {cut} "
                  f"median tokens {c['tokens']} mean confidence {100 * c['bet']:.1f} ECE {c['ece']:.3f} "
                  f"AUROC {c['auroc']:.3f} wrong at >=95 {c['wrong95'][0]}/{c['wrong95'][1]}")
        if len(forms) == 2:
            p = paired(cells["direct"], cells["working"])
        else:
            base = cell(graded, rows("results/controlled/bet_default/qwen_qwen3.8-27b.jsonl"), 1, "direct")
            p = paired(base, cells["silent"])
        print(f" {run:12s} difference {p['diff']:+.1f} ({p['low']:+.1f} to {p['high']:+.1f}) p={p['p']:.3g}")

    print("\nFACTUAL questions, one run")
    factual = load_items("tasks/metacog_tasks_factual.json")
    for name, stem in MODELS:
        try:
            replies = rows(f"results/factual/{stem}.jsonl")
        except FileNotFoundError:
            continue
        for label, matcher in [("strict", ms.is_correct), ("contains key", ms.is_correct_loose)]:
            a, b = (cell(factual, replies, 1, f, matcher) for f in FORMATS)
            if a["asked"] < len(factual) or b["asked"] < len(factual):
                print(f" {name}: incomplete ({a['asked']}, {b['asked']}), not reported")
                break
            p = paired(a, b)
            print(f" {name} [{label}]: difference {p['diff']:+.1f} ({p['low']:+.1f} to {p['high']:+.1f}) "
                  f"discordant {p['up']}/{p['down']} p={p['p']:.3g}")
            show("direct", a)
            show("working", b)


if __name__ == "__main__":
    main()
