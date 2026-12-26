import datetime
import json
import re
import unittest

import metacog_scoring as scoring

TIERS = json.load(open("tasks/metacog_tasks_graded_difficulty.json"))["tiers"]
ITEMS = [item for block in TIERS.values() for item in block["tasks"]]


class GradedDifficultyTasks(unittest.TestCase):
    def test_ids_and_questions_are_unique(self):
        self.assertEqual(len({i["id"] for i in ITEMS}), 120)
        self.assertEqual(len({i["question"] for i in ITEMS}), 120)

    def test_right_answer_passes_and_others_fail(self):
        for item in ITEMS:
            self.assertTrue(scoring.is_correct(item, item["correct_answer"]), item["id"])
            for bad in ("UNKNOWN", "0.5", "I am not sure"):
                self.assertFalse(scoring.is_correct(item, bad), item["id"])

    def test_answers_recomputed_another_way(self):
        for item in ITEMS:
            q, a, kind = item["question"], item["correct_answer"], item["category"]
            if kind == "multiplication":
                x, y = map(int, re.findall(r"\d+", q))
                self.assertEqual(int(a) // x, y)
                self.assertEqual(int(a) % x, 0)
            elif kind == "modular_power":
                x, n, m = map(int, re.findall(r"\d+", q))
                self.assertEqual(int(a), (x ** n) % m)
            elif kind == "letter_count":
                letter, chars = re.search(r"'(\w)'.*: (\w+)$", q).groups()
                self.assertEqual(int(a), len(re.findall(letter, chars)))
            elif kind == "weekday":
                d, month, y = re.search(r"is (\d+) (\w+) (\d+)\?", q).groups()
                m = datetime.datetime.strptime(month, "%B").month
                d, y = int(d), int(y)
                if m < 3:
                    m, y = m + 12, y - 1
                h = (d + 13 * (m + 1) // 5 + y + y // 4 - y // 100 + y // 400) % 7
                self.assertEqual(a, ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"][h])
            elif kind == "prime_count":
                low, high = map(int, re.findall(r"\d+", q))
                flags = [True] * (high + 1)
                flags[0:2] = [False, False]
                for p in range(2, high + 1):
                    for multiple in range(p * p, high + 1, p):
                        flags[multiple] = False
                self.assertEqual(int(a), sum(flags[low:]))
            elif kind == "kth_smallest":
                k = int(re.search(r"number (\d+)", q).group(1))
                values = list(map(int, re.findall(r"\d+", q.split("? ")[1])))
                self.assertEqual(sum(v < int(a) for v in values), k - 1)


if __name__ == "__main__":
    unittest.main()
