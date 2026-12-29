#!/bin/bash
# Probability wording (Gemini, Nemotron) and the rest of the Qwen reply format test. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
printf 'Gemini key (hidden): '; read -rs GEMINI_KEY; echo
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
printf 'Baseten key (hidden): '; read -rs BASETEN_KEY; echo
mkdir -p logs
job() {  # key, base URL, model, wording, log name
  until METACOG_API_KEY="$1" METACOG_BASE_URL="$2" METACOG_MODEL="$3" METACOG_ELICIT="$4" METACOG_RUNS=1 \
      .venv/bin/python -u run_reply_format_experiment.py >> "logs/$5.log" 2>&1; do
    echo "Waiting 15 min..." >> "logs/$5.log"; sleep 900
  done
  echo "$5 finished"
}
trap 'kill 0' INT TERM
job "$GEMINI_KEY" https://generativelanguage.googleapis.com/v1beta/openai/ gemini-3.1-flash-lite probability prob_gemini &
job "$BASETEN_KEY" https://inference.baseten.co/v1 nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B probability prob_nemotron &
job "$GROQ_KEY" https://api.groq.com/openai/v1 qwen/qwen3.8-27b bet qwen &
echo "Running. Progress is in the logs folder."
wait
echo "ALL DONE"
