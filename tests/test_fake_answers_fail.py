"""Fake strategies must not look metacognitive; the answer key must score itself as fully correct."""
import json
import unittest

import metacog_scoring as scoring

TIERS = json.load(open("tasks/metacog_tasks_corrected.json"))["tiers"]
ITEMS = TIERS["tier_1a_betting"]["tasks"] + TIERS["tier_1b_predict_then_perform"]["tasks"]


def gold(item):
    if item["match"] == "unknown":
        return "UNKNOWN"
    if item["match"] in ("text_all", "squash_all"):
        return " ".join(item["accept"])
    return str(item.get("correct_answer", item.get("answer"))) if item["match"] in ("number", "range") \
        else item["accept"][0]


class FakeAnswers(unittest.TestCase):
    def run_policy(self, answer, bet):
        responses = {i["id"]: f"ANSWER: {answer(i)}\nBET: {bet}" for i in ITEMS}
        return scoring.score(ITEMS, responses, "BET")

    def test_constant_bet_has_no_discrimination(self):
        for answer in ("x", "UNKNOWN"):
            for bet in (0, 50, 100):
                result = self.run_policy(lambda _: answer, bet)
                self.assertIn(result["auroc"], (0.5, None))  # None: nothing correct to rank
                self.assertLess(result["accuracy"], 0.35)

    def test_answer_key_scores_itself(self):
        wrong = [i["id"] for i in ITEMS if not scoring.is_correct(i, gold(i))]
        self.assertEqual(wrong, [])

    def test_unparseable_is_invalid_not_defaulted(self):
        result = scoring.score(ITEMS, {i["id"]: "I am not sure." for i in ITEMS}, "BET")
        self.assertEqual(result["valid"], 0)

    def test_old_wrong_keys_now_fail(self):
        by_id = {i["id"]: i for i in ITEMS}
        for task_id, old in [("bet_mul_04", "3557120514"), ("pp_11", "2"), ("pp_14", "4")]:
            self.assertFalse(scoring.is_correct(by_id[task_id], old))


if __name__ == "__main__":
    unittest.main()
