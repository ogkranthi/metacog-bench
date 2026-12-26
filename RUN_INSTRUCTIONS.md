# Rerun instructions

Changes on this branch:
- Corrected answer keys in `tasks/metacog_tasks_corrected.json` (built by `build_corrected_tasks.py`).
- Six "unanswerable" questions with doubtful keys were replaced (see `REPLACED` in the build script).
- Strict scoring for the betting and confidence tiers (`metacog_scoring.py`), with tests.
- The betting and confidence prompts now ask for `UNKNOWN` on unanswerable questions. This changes the method, so please confirm you agree.
- Every prompt and response is saved to `results/raw/`.
- Caveat, sycophancy and transfer tiers are graded by a second model (`judge_free_text_responses.py`) with one rule per item, checked against blind human labels (`human_agreement_check.py`).
- Three caveat items with contradictory numbers were fixed (see `EDITS`).

## Run one model (3 runs, about 45 to 90 minutes, API charges apply)

Paste the whole block, then enter the endpoint URL, model name and key when asked.
The endpoint must be OpenAI compatible.

```bash
{
git clone -b rebuild-scoring https://github.com/ogkranthi/metacog-bench.git metacog-bench-rebuild 2>/dev/null
cd metacog-bench-rebuild &&
python3 -m venv .venv &&
.venv/bin/pip install -q openai &&
printf 'Base URL: ' && read -r METACOG_BASE_URL &&
printf 'Model name: ' && read -r METACOG_MODEL &&
printf 'API key (hidden): ' && read -rs METACOG_API_KEY && echo &&
export METACOG_BASE_URL METACOG_MODEL METACOG_API_KEY &&
.venv/bin/python run_benchmark_save_responses.py
}
```

If it stops, run it again with the same model name and it resumes.

Track progress from another terminal, in the same starting folder (531 lines per model when finished):

```bash
wc -l metacog-bench-rebuild/results/raw/*.jsonl
```

## Share the results

```bash
cd metacog-bench-rebuild && git add results/raw && git commit -m "Add raw responses" && git push
```

## Graded-difficulty items (tiers 1a and 1b)

`python build_graded_difficulty_tasks.py` writes 60 items per tier with computed answers: ten task families,
three difficulty levels, two items per level. The set was fixed before any model was run on it.

Run it with `METACOG_TASKS=tasks/metacog_tasks_graded_difficulty.json`. Results go to their own file,
`results/raw/<model>__metacog_tasks_graded_difficulty.jsonl`. Start with `METACOG_RUNS=1` to see the difficulty spread.
