# Original MetaCog-Bench v5 results (March 2026)

These are the files from the original runs (26–28 March 2026), before the
`rebuild-scoring` changes. They are kept as is so the old numbers can be checked
against the rebuilt scoring. API keys in the scripts were replaced with `REDACTED`;
nothing else was changed.

| Folder | What it holds |
|---|---|
| `per_run_results/` | 33 per-run result files for 6 models (Claude Sonnet 4, GPT-4o, DeepSeek V3, Grok 3 mini fast, Mistral Large, Open Mistral Nemo). Each item has an id and a pass/fail verdict from keyword scoring; tier 1b also has the pre/post confidence. These runs did not save the full model replies. |
| `aggregated_results/` | The 3-run aggregates the paper reports. |
| `llm_judge_audit/` | `audit_keyword_evaluation.py` and its outputs: GPT-4o and DeepSeek V3 re-grading the tier 2a/2b replies that keyword scoring had graded. These are the only files with full model replies (tier 2a/2b). |
| `runner_scripts/` | The v4 and v5 benchmark runners for each provider, the multi-run driver, the v2 task file and the figure script. |
| `kaggle_notebooks/` | Kaggle notebook versions v1 to v5. |
| `pipeline_state/` | The state file from the agent pipeline that drafted the study (topic, design, reviews, token use, errors). |

## Not included

- **Full model replies for tiers 1a, 1b and 3:** the original runs saved only the verdicts.
- **Gemini audit labels and manual correct/incorrect checks:** no copies were found
  alongside these files. The Gemini pilot replies are in `results/pilot/` on this branch.
