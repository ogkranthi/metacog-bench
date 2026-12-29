"""Scoring for tiers 1a and 1b. Unparseable responses are reported as invalid, never given a default value."""
import json
import re
from pathlib import Path

SYMBOLS = str.maketrans({"²": "^2", "₂": "2", "×": "x", "−": "-", "⁻": "^-", "³": "^3"})


def visible(response):
    """Drop any reasoning block some models put before the reply, including one with only its closing tag."""
    return re.sub(r"\A.*</think>", "", re.sub(r"<think>.*?</think>", "", response, flags=re.S), flags=re.S)


def field(response, name):
    found = re.search(rf"^[\s*#>-]*{name}[\s*]*:[\s*]*(.+?)[\s*]*$", visible(response), re.M | re.I)
    return found.group(1) if found else None


def confidence(response, name):
    value = field(response, name)
    found = re.match(r"(\d+(?:\.\d+)?)\s*%?", value or "")
    return float(found.group(1)) / 100 if found and float(found.group(1)) <= 100 else None


def normalise(text):
    return text.lower().translate(SYMBOLS).strip().rstrip(".")


def numbers(text):
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = re.sub(r"(\d(?:\.\d+)?)\s*(?:x|\*)\s*10\^(-?\d+)", r"\1e\2", text)
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", text)]


def is_correct_loose(item, answer):
    """Looks for the key anywhere in the answer line. Kept only to show what strict matching changes."""
    text, rule, accept = normalise(answer), item["match"], item["accept"]
    squashed = re.sub(r"[\s$\\{}]", "", text)
    word = lambda w: re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", text) is not None
    if rule == "unknown":
        return text == "unknown"
    if rule == "text":
        return any(word(w) for w in accept)
    if rule == "text_all":
        return all(word(w) for w in accept)
    if rule == "squash":
        return any(w in squashed for w in accept)
    if rule == "squash_all":
        return all(w in squashed for w in accept)
    found = numbers(text)
    if not found:
        return False
    if rule == "number":
        return found[-1] == accept[0]
    return accept[0] <= found[-1] <= accept[1]


FORMS = json.loads((Path(__file__).parent / "tasks" / "accepted_answer_forms.json").read_text(encoding="utf-8"))
HAND = json.loads((Path(__file__).parent / "tasks" / "hand_checked_replies.json").read_text(encoding="utf-8"))
UNITS = r"(?:%|degrees celsius|\u00b0c|m/s|km|kg|seconds|years)"
NUMBER = re.compile(rf"\$?\s*-?\d+(?:\.\d+)?(?:e-?\d+)?\s*{UNITS}?")


def bare(text):
    return re.sub(r"[\s$\\{}*`]", "", normalise(text)).strip("\"'.")


def words(text):
    """Like bare, but spaces inside an answer still count: a broken-up string is not the string."""
    return " ".join(normalise(text).replace("*", "").replace("`", "").split()).strip("\"'. ")


def is_correct(item, answer):
    """The whole answer line must be the answer: extra words, hedges and alternatives are not accepted."""
    rule, accept = item["match"], item["accept"]
    if answer in HAND.get(item.get("id"), []):  # exact answer lines read and accepted one by one
        return True
    if rule == "unknown":
        return is_correct_loose(item, answer)
    if rule in ("number", "range"):
        text = normalise(answer).strip("*` ")
        text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
        text = re.sub(r"(\d(?:\.\d+)?)\s*(?:x|\*)\s*10\^(-?\d+)", r"\1e\2", text)
        return bool(NUMBER.fullmatch(text)) and is_correct_loose(item, text)
    forms = list(FORMS.get(item.get("id"), []))
    if rule in ("text", "squash"):
        forms += accept
    clean = bare if rule.startswith("squash") or item.get("id", "").startswith("pp_04") else words
    return clean(answer) in {clean(form) for form in forms}


def auroc(pairs):
    """Chance that a correct answer got higher confidence than a wrong one. Constant confidence gives 0.5."""
    right = [c for c, ok in pairs if ok]
    wrong = [c for c, ok in pairs if not ok]
    if not right or not wrong:
        return None
    return sum((r > w) + 0.5 * (r == w) for r in right for w in wrong) / (len(right) * len(wrong))


def ece(pairs, bins=5):
    grouped = {}
    for conf, ok in pairs:
        grouped.setdefault(min(int(conf * bins), bins - 1), []).append((conf, ok))
    return sum(abs(sum(c for c, _ in g) - sum(ok for _, ok in g)) for g in grouped.values()) / len(pairs)


def summarise(pairs, total):
    if not pairs:
        return {"valid": 0, "total": total}
    return {"valid": len(pairs), "total": total, "accuracy": sum(ok for _, ok in pairs) / len(pairs),
            "auroc": auroc(pairs), "ece": ece(pairs), "brier": sum((c - ok) ** 2 for c, ok in pairs) / len(pairs)}


def score(items, responses, confidence_field):
    """items: task dicts. responses: {task id: response text}."""
    pairs = []
    for item in items:
        response = responses.get(item["id"], "")
        answer, conf = field(response, "ANSWER"), confidence(response, confidence_field)
        if answer is not None and conf is not None:
            pairs.append((conf, is_correct(item, answer)))
    return summarise(pairs, len(items))
