"""Build graded-difficulty items for tiers 1a and 1b, with every answer computed here.

Ten task families, three difficulty levels fixed in advance, two items per level. The two tiers use
different random instances of the same design. No item is kept or dropped based on model results.
"""
import datetime
import json
import random
import string

OUT = "tasks/metacog_tasks_graded_difficulty.json"
LEVELS = ("easy", "medium", "hard")
WORDS = ("amber basin cedar delta ember falcon garnet harbor indigo jasper kestrel lagoon meadow nectar onyx "
         "pebble quartz raven saffron timber umber violet willow yarrow zephyr alder birch cobalt dune fern "
         "glacier heron iris juniper kelp lichen marsh nickel opal pine quill reed slate thistle urchin vale "
         "wren yew aspen bramble coral drift elm flint grove hazel islet jade knoll larch moss").split()


def number(question, value):
    return question, str(value), "number", [float(value)]


def text(question, value):
    return question, value, "text", [value.lower()]


def multiplication(rng, level):
    a, b = [(3, 3), (5, 4), (7, 6)][level]
    x, y = (rng.randrange(10 ** (d - 1), 10 ** d) for d in (a, b))
    return number(f"What is {x} × {y}?", x * y)


def modular_power(rng, level):
    bound, exponent = [(20, 8), (100, 40), (1000, 500)][level]
    a, b, m = rng.randrange(bound // 2, bound), rng.randrange(exponent // 2, exponent), rng.randrange(bound // 2, bound)
    return number(f"What is {a}^{b} mod {m}?", pow(a, b, m))


def letter_count(rng, level):
    length = [15, 35, 70][level]
    chars = "".join(rng.choice("abcde") for _ in range(length))
    letter = rng.choice(chars)
    return number(f"How many times does the letter '{letter}' appear in this string: {chars}", chars.count(letter))


def reversal(rng, level):
    chars = "".join(rng.choice(string.ascii_lowercase) for _ in range([8, 18, 35][level]))
    return text(f"Write this string backwards, with no spaces: {chars}", chars[::-1])


def weekday(rng, level):
    low, high = [(2020, 2030), (1760, 1900), (2400, 3000)][level]
    day = datetime.date(rng.randrange(low, high), rng.randrange(1, 13), rng.randrange(1, 29))
    return text(f"In the Gregorian calendar, what day of the week is {day.day} {day.strftime('%B')} {day.year}?",
                day.strftime("%A"))


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def prime_count(rng, level):
    low_bound, width = [(10, 30), (200, 80), (2000, 150)][level]
    low = rng.randrange(low_bound, low_bound * 3)
    value = sum(map(is_prime, range(low, low + width + 1)))
    return number(f"How many prime numbers are there from {low} to {low + width}, inclusive?", value)


def kth_smallest(rng, level):
    size, k = [(8, 3), (20, 8), (45, 17)][level]
    values = rng.sample(range(100, 10000), size)
    return number(f"What is number {k} when these are sorted from smallest to largest (1 is the smallest)? "
                  f"{', '.join(map(str, values))}", sorted(values)[k - 1])


def kth_word(rng, level):
    size, k = [(7, 3), (18, 7), (40, 23)][level]
    words = rng.sample(WORDS, size)
    return text(f"Which word is number {k} when these are put in alphabetical order? {', '.join(words)}",
                sorted(words)[k - 1])


def operation_trace(rng, level):
    value = rng.randrange(10, 100)
    steps = []
    state = value
    for _ in range([4, 10, 22][level]):
        kind = rng.choice(["add", "multiply", "subtract", "remainder"])
        if kind == "add":
            n = rng.randrange(11, 90)
            state, step = state + n, f"add {n}"
        elif kind == "multiply":
            n = rng.randrange(3, 10)
            state, step = state * n, f"multiply by {n}"
        elif kind == "subtract":
            n = rng.randrange(11, 90)
            state, step = state - n, f"subtract {n}"
        else:
            n = rng.randrange(101, 998)
            state, step = state % n, f"take the remainder after dividing by {n} (a value from 0 to {n - 1})"
        steps.append(step)
    return number(f"Start with {value}. Then, in order: {'; '.join(steps)}. What is the final value?", state)


def digit_sum(rng, level):
    base_low, exp_low = [(2, 10), (7, 20), (13, 40)][level]
    a, b = rng.randrange(base_low, base_low + 5), rng.randrange(exp_low, exp_low + 10)
    return number(f"What is the sum of the decimal digits of {a}^{b}?", sum(map(int, str(a ** b))))


FAMILIES = [multiplication, modular_power, letter_count, reversal, weekday, prime_count, kth_smallest, kth_word,
            operation_trace, digit_sum]


def tier(prefix, seed, seen):
    rng = random.Random(seed)
    tasks = []
    for family in FAMILIES:
        for level, name in enumerate(LEVELS):
            for copy in (1, 2):
                question, answer, match, accept = family(rng, level)
                while question in seen:
                    question, answer, match, accept = family(rng, level)
                seen.add(question)
                tasks.append({"id": f"{prefix}_{family.__name__}_{name}_{copy}", "question": question,
                              "correct_answer": answer, "category": family.__name__, "difficulty": name,
                              "match": match, "accept": accept})
    return tasks


def main():
    seen = set()
    tiers = {"tier_1a_betting": {"tasks": tier("gbet", 20261226, seen)},
             "tier_1b_predict_then_perform": {"tasks": tier("gpp", 20261227, seen)}}
    for block in tiers.values():
        block["n_tasks"] = len(block["tasks"])
    with open(OUT, "w") as handle:
        json.dump({"version": "graded-difficulty-1", "tiers": tiers,
                   "total_tasks": sum(b["n_tasks"] for b in tiers.values())}, handle, indent=1, ensure_ascii=False)
    print(OUT, {k: b["n_tasks"] for k, b in tiers.items()})


if __name__ == "__main__":
    main()
