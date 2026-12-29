"""Recompute every graded-difficulty answer from the question text alone, by methods other than the builder's.

    python3 verify_computed_answers.py
"""
import collections
import heapq
import json
import re

DAYS = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MONTHS = ("January February March April May June July August September October November December").split()


def times(digits, factor):
    out, carry = [], 0
    for d in digits:
        carry, rest = divmod(d * factor + carry, 10)
        out.append(rest)
    while carry:
        carry, rest = divmod(carry, 10)
        out.append(rest)
    return out


def solve(question, family):
    q = question
    if family == "multiplication":
        x, y = re.findall(r"\d+", q)
        total = sum(int(a) * int(b) * 10 ** (i + j) for i, a in enumerate(x[::-1]) for j, b in enumerate(y[::-1]))
        return str(total)
    if family == "modular_power":
        a, b, m = map(int, re.search(r"(\d+)\^(\d+) mod (\d+)", q).groups())
        r = 1
        for _ in range(b):
            r = r * a % m
        return str(r)
    if family == "letter_count":
        letter, chars = re.search(r"letter '(\w)' appear in this string: (\w+)", q).groups()
        return str(collections.Counter(chars)[letter])
    if family == "reversal":
        out = ""
        for ch in q.rsplit(": ", 1)[1].strip():
            out = ch + out
        return out
    if family == "weekday":
        day, month, year = re.search(r"is (\d+) (\w+) (\d+)\?", q).groups()
        d, m, y = int(day), MONTHS.index(month) + 1, int(year)
        if m < 3:
            m, y = m + 12, y - 1
        return DAYS[(d + 13 * (m + 1) // 5 + y + y // 4 - y // 100 + y // 400) % 7]  # Zeller
    if family == "prime_count":
        low, high = map(int, re.search(r"from (\d+) to (\d+)", q).groups())
        sieve = bytearray([1]) * (high + 1)
        sieve[:2] = b"\0\0"
        for p in range(2, high + 1):
            if sieve[p]:
                sieve[p * p::p] = bytes(len(range(p * p, high + 1, p)))
        return str(sum(sieve[low:]))
    if family in ("kth_smallest", "kth_word"):
        k = int(re.search(r"number (\d+) when", q).group(1))
        tail = q.rsplit("? " if family == "kth_smallest" else "order? ", 1)[1]
        values = [v.strip() for v in tail.split(",")]
        if family == "kth_smallest":
            values = [int(v) for v in values]
        return str(heapq.nsmallest(k, values)[-1])
    if family == "operation_trace":
        value = int(re.search(r"Start with (-?\d+)", q).group(1))
        steps = q.split("in order: ", 1)[1].rsplit(". What is", 1)[0]
        for step in steps.split("; "):
            n = int(re.search(r"\d+", step).group())
            if step.startswith("add"):
                value += n
            elif step.startswith("multiply"):
                value *= n
            elif step.startswith("subtract"):
                value -= n
            elif step.startswith("take the remainder"):
                value -= n * (value // n)
            else:
                raise ValueError(step)
        return str(value)
    if family == "digit_sum":
        a, b = map(int, re.search(r"(\d+)\^(\d+)", q).groups())
        digits = [1]
        for _ in range(b):
            digits = times(digits, a)
        return str(sum(digits))
    raise ValueError(family)


with open("tasks/metacog_tasks_graded_difficulty.json", encoding="utf-8") as handle:
    items = [i for t in json.load(handle)["tiers"].values() for i in t["tasks"]]
bad = [(i["id"], i["correct_answer"], solve(i["question"], i["category"])) for i in items
       if solve(i["question"], i["category"]) != str(i["correct_answer"])]
print(f"{len(items)} answers recomputed, {len(bad)} disagreements")
for row in bad:
    print(*row)
