#!/bin/bash
# Reasoning effort, repeat runs and factual questions. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
printf 'NVIDIA key (hidden): '; read -rs NVIDIA_KEY; echo
printf 'Gemini key (hidden): '; read -rs GEMINI_KEY; echo
mkdir -p logs
Q=https://api.groq.com/openai/v1
N=https://integrate.api.nvidia.com/v1
G=https://generativelanguage.googleapis.com/v1beta/openai/
F=tasks/metacog_tasks_factual.json
job() {  # log name, then settings as NAME=value
  local log="$1"; shift
  until env "$@" .venv/bin/python -u run_reply_format_experiment.py >> "logs/$log.log" 2>&1; do
    echo "Waiting 2 min..." >> "logs/$log.log"; sleep 120
  done
  echo "$log finished"
}
groq() {  # log, model, price in, price out, cap in dollars, extra settings
  local log="$1" model="$2" in="$3" out="$4" cap="$5"; shift 5
  job "$log" METACOG_API_KEY="$GROQ_KEY" METACOG_BASE_URL=$Q METACOG_MODEL="$model" \
    METACOG_PRICE_IN="$in" METACOG_PRICE_OUT="$out" METACOG_MAX_USD="$cap" "$@"
}
S20=openai/gpt-oss-20b; S120=openai/gpt-oss-120b; QW=qwen/qwen3.8-27b
trap 'kill 0' INT TERM
# one queue per model, to stay inside the per-minute limits
( groq effort_qwen_high $QW 0.80 4.00 4.00 METACOG_REASONING=high METACOG_MAX_TOKENS=8192 METACOG_RUNS=1
  groq factual_qwen $QW 0.80 4.00 1.20 METACOG_TASKS=$F METACOG_RUNS=1
  groq repeat2_qwen $QW 0.80 4.00 1.00 METACOG_RUNS=2 ) &
( for e in low high; do groq effort_20b_$e $S20 0.17 0.36 0.40 METACOG_REASONING=$e METACOG_MAX_TOKENS=8192 METACOG_RUNS=1; done
  groq factual_20b $S20 0.17 0.36 0.30 METACOG_TASKS=$F METACOG_RUNS=1
  groq repeat2_20b $S20 0.17 0.36 0.30 METACOG_RUNS=2 ) &
( for e in low high; do groq effort_120b_$e $S120 0.33 0.71 0.80 METACOG_REASONING=$e METACOG_MAX_TOKENS=8192 METACOG_RUNS=1; done
  groq factual_120b $S120 0.33 0.71 0.50 METACOG_TASKS=$F METACOG_RUNS=1 ) &
( for s in "repeat2_qwen4 METACOG_RUNS=2" "factual_qwen4 METACOG_RUNS=1 METACOG_TASKS=$F"; do
    set -- $s; log=$1; shift
    job "$log" METACOG_API_KEY="$NVIDIA_KEY" METACOG_BASE_URL=$N METACOG_MODEL=qwen/qwen4-35b-a3b "$@"
  done ) &
job factual_gemini METACOG_API_KEY="$GEMINI_KEY" METACOG_BASE_URL=$G METACOG_MODEL=gemini-3.1-flash-lite METACOG_TASKS=$F METACOG_RUNS=1 &
echo "Running. Progress is in the logs folder."
wait
echo "ALL DONE"
