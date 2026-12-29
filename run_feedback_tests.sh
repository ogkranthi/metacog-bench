#!/bin/bash
# Matched feedback test, then a second run of the reply format test. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
printf 'Gemini key (hidden): '; read -rs GEMINI_KEY; echo
printf 'Baseten key (hidden): '; read -rs BASETEN_KEY; echo
mkdir -p logs
G=https://generativelanguage.googleapis.com/v1beta/openai/
B=https://inference.baseten.co/v1
job() {  # key, base URL, model, log name, script
  until METACOG_API_KEY="$1" METACOG_BASE_URL="$2" METACOG_MODEL="$3" METACOG_RUNS=2 \
      .venv/bin/python -u "$5" >> "logs/$4.log" 2>&1; do
    echo "Waiting 15 min..." >> "logs/$4.log"; sleep 900
  done
  echo "$4 finished"
}
model() {  # key, base URL, model, short name
  job "$1" "$2" "$3" "feedback_$4" run_matched_feedback.py
  job "$1" "$2" "$3" "repeat_$4" run_reply_format_experiment.py
}
trap 'kill 0' INT TERM
model "$GEMINI_KEY" $G gemini-3.1-flash-lite gemini &
model "$BASETEN_KEY" $B deepseek-ai/DeepSeek-V4.1-Flash-1214 deepseek &
model "$BASETEN_KEY" $B zai-org/GLM-5.3-Flash glm &
model "$BASETEN_KEY" $B nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B nemotron &
model "$BASETEN_KEY" $B openai/gpt-oss-120b gptoss &
echo "Running. Progress is in the logs folder."
wait
echo "ALL DONE"
