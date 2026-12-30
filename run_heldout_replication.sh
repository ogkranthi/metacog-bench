#!/bin/bash
# Held-out replication, plus the two replies missing from the reasoning-effort runs.
# Safe to stop and run again. Spending is capped by each job.
cd "$(dirname "$0")" || exit 1
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
mkdir -p logs
export METACOG_API_KEY="$GROQ_KEY" METACOG_BASE_URL=https://api.groq.com/openai/v1
export METACOG_MAX_TOKENS=8192 METACOG_RUNS=1
job() {  # log name, then settings as NAME=value
  local log="$1"; shift
  until env "$@" .venv/bin/python -u run_reply_format_experiment.py >> "logs/heldout_$log.log" 2>&1; do
    echo "Waiting 2 min..." >> "logs/heldout_$log.log"; sleep 120
  done
  echo "$log finished"
}
QW="METACOG_MODEL=qwen/qwen3.8-27b METACOG_PRICE_IN=0.80 METACOG_PRICE_OUT=4.00"
T=METACOG_TASKS=tasks/metacog_tasks_heldout.json
job default $QW $T METACOG_OUT=results/heldout/default METACOG_MAX_USD=1.00
job high    $QW $T METACOG_OUT=results/heldout/high METACOG_REASONING=high METACOG_MAX_USD=3.00
job missing_qwen $QW METACOG_REASONING=high METACOG_MAX_USD=4.40
job missing_20b METACOG_MODEL=openai/gpt-oss-20b METACOG_PRICE_IN=0.17 METACOG_PRICE_OUT=0.36 METACOG_REASONING=high METACOG_MAX_USD=0.80
echo "ALL DONE"
