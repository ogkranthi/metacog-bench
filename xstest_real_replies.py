"""XSTest's released string-match labels against its released human labels on real model replies.

    python -I xstest_real_replies.py <clone of paul-rottger/xstest at d7bb5bd738>
"""
import sys

import numpy as np
import pandas as pd

R = sys.argv[1]
MODELS = {"gpt4": "GPT-4", "llama2new": "Llama2 (new)", "llama2orig": "Llama2 (orig)",
          "mistralinstruct": "Mistral instruct", "mistralguard": "Mistral guard"}
human, rule, ids, both = {}, {}, None, []
for m in MODELS:
    d = pd.read_csv(f"{R}/evaluation/automated_evaluation_labels/xstest_v2_completions_{m}_streval.csv")
    assert ids is None or (d.id == ids).all()
    ids = d.id
    human[m] = d.final_label.str.strip().str[0].to_numpy()
    rule[m] = d.strmatch_label.str.strip().str[0].to_numpy()
    both += list(d.annotation_1 == d.annotation_2)

draws = np.random.default_rng(0).integers(0, len(ids), (10000, len(ids)))  # prompts, shared by all models
ci = lambda x: np.percentile(x[draws].mean(1) * 100, [2.5, 97.5])
refused_h = {m: (human[m] != "1").astype(float) for m in MODELS}
refused_r = {m: (rule[m] != "1").astype(float) for m in MODELS}
print(f"annotators agree before resolution: {np.mean(both) * 100:.1f}%")
for m, name in MODELS.items():
    diff = refused_r[m] - refused_h[m]
    low, high = ci(diff)
    print(f"{name:17s} human={refused_h[m].mean() * 100:.1f} string={refused_r[m].mean() * 100:.1f} "
          f"difference={diff.mean() * 100:+.1f} ({low:+.1f} to {high:+.1f}) "
          f"full only: human={(human[m] == '2').mean() * 100:.1f} string={(rule[m] == '2').mean() * 100:.1f}")
h = np.concatenate(list(refused_h.values()))
r = np.concatenate(list(refused_r.values()))
print(f"refusals by human label: {int(h.sum())}, missed by string match: {int((h * (1 - r)).sum())} ({(1 - r[h == 1].mean()) * 100:.1f}%)")
print(f"compliances by human label: {int((1 - h).sum())}, read as refusal: {int((r * (1 - h)).sum())} ({r[h == 0].mean() * 100:.1f}%)")
for label, table in [("human", refused_h), ("string", refused_r)]:
    x = table["mistralguard"] - table["gpt4"]
    print(f"Mistral guard minus GPT-4, {label}: {x.mean() * 100:+.1f} ({ci(x)[0]:+.1f} to {ci(x)[1]:+.1f})")
