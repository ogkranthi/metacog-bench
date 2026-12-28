#!/bin/bash
# Reply format test on more models. Runs alongside run_more_format_tests.sh. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
printf 'Baseten key (hidden): '; read -rs BASETEN_KEY; echo
mkdir -p logs
job() {  # key, base URL, model, log name
  until METACOG_API_KEY="$1" METACOG_BASE_URL="$2" METACOG_MODEL="$3" METACOG_RUNS=1 \
      .venv/bin/python -u run_reply_format_experiment.py >> "logs/$4.log" 2>&1; do
    echo "Waiting 15 min..." >> "logs/$4.log"; sleep 900
  done
  echo "$4 finished"
}
trap 'kill 0' INT TERM
B=https://inference.baseten.co/v1
job "$BASETEN_KEY" $B deepseek-ai/DeepSeek-V4.1-Flash-1214 deepseek &
job "$BASETEN_KEY" $B zai-org/GLM-5.3-Flash glm &
job "$BASETEN_KEY" $B nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B nemotron &
job "$GROQ_KEY" https://api.groq.com/openai/v1 openai/gpt-oss-20b gptoss20b &
echo "Running. Progress is in the logs folder."
wait
echo "ALL DONE"
