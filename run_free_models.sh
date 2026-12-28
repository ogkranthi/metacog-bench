#!/bin/bash
# Graded-difficulty runs and free-text judging on free API tiers. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
# Usage: run_free_models.sh [gemini|groq|judge|baseten|finish]   (no argument runs gemini and groq; judge only grades, with Qwen)
PART=${1:-both}
if [ "$PART" != groq ] && [ "$PART" != judge ] && [ "$PART" != baseten ] && [ "$PART" != finish ]; then printf 'Gemini key (hidden): '; read -rs GEMINI_KEY; echo; fi
if [ "$PART" != gemini ] && [ "$PART" != baseten ] && [ "$PART" != finish ]; then printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo; fi
GEMINI=https://generativelanguage.googleapis.com/v1beta/openai/
GROQ=https://api.groq.com/openai/v1
GRADED=tasks/metacog_tasks_graded_difficulty.json
JUDGE=openai/gpt-oss-120b
PY=.venv/bin/python

if [ "$PART" = baseten ] || [ "$PART" = finish ]; then printf 'Baseten key (hidden): '; read -rs BASETEN_KEY; echo; fi
retry() { until "$@"; do echo "Waiting 15 min..."; sleep 900; done; }
use() { export METACOG_API_KEY="$1" METACOG_BASE_URL="$2" METACOG_MODEL="$3"; }

# The last gpt-oss questions, served by Baseten after Groq's daily limit.
if [ "$PART" = finish ]; then
  use "$BASETEN_KEY" https://inference.baseten.co/v1 openai/gpt-oss-120b
  METACOG_TASKS=$GRADED METACOG_RUNS=1 retry $PY run_benchmark_save_responses.py
  echo "ALL DONE"; exit 0
fi

if [ "$PART" = judge ] || [ "$PART" = baseten ]; then
  if [ "$PART" = judge ]; then
    JUDGE=qwen/qwen3.8-27b; TAG=qwen; use "$GROQ_KEY" "$GROQ" "$JUDGE"
  else
    JUDGE=deepseek-ai/DeepSeek-V4.1-Flash-1214; TAG=deepseek; use "$BASETEN_KEY" https://inference.baseten.co/v1 "$JUDGE"
  fi
  mkdir -p results/judged
  retry bash -c "$PY judge_free_text_responses.py fake > results/judged/fake_check_$TAG.txt"
  cat results/judged/fake_check_$TAG.txt
  if grep -q 'Not failed: \[\]' results/judged/fake_check_$TAG.txt; then
    retry $PY judge_free_text_responses.py results/raw/gemini-3.1-flash-lite.jsonl
    echo "ALL DONE"
  else
    echo "Judge passed an empty reply, so judging was skipped."
  fi
  exit 0
fi

if [ "$PART" != groq ]; then
echo "== 1/4 Gemini, graded questions, 3 runs"
use "$GEMINI_KEY" "$GEMINI" gemini-3.1-flash-lite
METACOG_TASKS=$GRADED METACOG_RUNS=3 retry $PY run_benchmark_save_responses.py
fi
if [ "$PART" = gemini ]; then echo "ALL DONE"; exit 0; fi

for MODEL in qwen/qwen3.8-27b openai/gpt-oss-120b; do
  echo "== graded questions: $MODEL, 1 run"
  use "$GROQ_KEY" "$GROQ" "$MODEL"
  METACOG_TASKS=$GRADED METACOG_RUNS=1 retry $PY run_benchmark_save_responses.py
done

echo "== 4/4 judge the free-text answers with $JUDGE"
use "$GROQ_KEY" "$GROQ" "$JUDGE"
mkdir -p results/judged
retry bash -c "$PY judge_free_text_responses.py fake > results/judged/fake_check.txt"
cat results/judged/fake_check.txt
if grep -q 'Not failed: \[\]' results/judged/fake_check.txt; then
  retry $PY judge_free_text_responses.py results/raw/gemini-3.1-flash-lite.jsonl
else
  echo "Judge passed an empty reply, so judging was skipped."
fi
echo "ALL DONE"
