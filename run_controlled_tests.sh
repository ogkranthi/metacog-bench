#!/bin/bash
# Controlled checks on Qwen3.8 at default reasoning effort, same provider, same output limit, same day.
# Safe to stop and run again. Spending is capped at about $2.50 in total.
cd "$(dirname "$0")" || exit 1
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
mkdir -p logs
export METACOG_API_KEY="$GROQ_KEY" METACOG_BASE_URL=https://api.groq.com/openai/v1 METACOG_MODEL=qwen/qwen3.8-27b
export METACOG_PRICE_IN=0.80 METACOG_PRICE_OUT=4.00 METACOG_MAX_TOKENS=8192 METACOG_RUNS=1
job() {  # name, cap in dollars, extra settings
  local name="$1" cap="$2"; shift 2
  until env METACOG_MAX_USD="$cap" METACOG_OUT="results/controlled/$name" "$@" \
        .venv/bin/python -u run_reply_format_experiment.py >> "logs/controlled_$name.log" 2>&1; do
    echo "Waiting 2 min..." >> "logs/controlled_$name.log"; sleep 120
  done
  echo "$name finished: $(ls results/controlled/$name)"
}
job bet_default 1.20
job probability 1.20 METACOG_ELICIT=probability
job silent 0.30 METACOG_FORMAT=silent
echo "ALL DONE"
