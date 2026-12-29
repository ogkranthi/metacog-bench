#!/bin/bash
# Four more model families on NVIDIA's free endpoints: reply format test, then matched feedback. Safe to rerun.
cd "$(dirname "$0")" || exit 1
printf 'NVIDIA key (hidden): '; read -rs KEY; echo
mkdir -p logs
job() {  # model, log name, script
  tries=0
  until METACOG_API_KEY="$KEY" METACOG_BASE_URL=https://integrate.api.nvidia.com/v1 METACOG_MODEL="$1" METACOG_RUNS=1 \
      .venv/bin/python -u "$3" >> "logs/$2.log" 2>&1; do
    tries=$((tries+1)); [ $tries -ge 8 ] && { echo "$2 gave up, see logs/$2.log"; return 1; }
    echo "Waiting 5 min..." >> "logs/$2.log"; sleep 300
  done
  echo "$2 finished"
}
model() { job "$1" "new_format_$2" run_reply_format_experiment.py && job "$1" "new_feedback_$2" run_matched_feedback.py; }
trap 'kill 0' INT TERM
model qwen/qwen4-35b-a3b qwen4 &
model moonshotai/kimi-k3.1-pro kimi &
model minimaxai/minimax-m3.1-flash minimax &
model google/gemma-3-12b-it gemma &
wait
echo "ALL DONE"
