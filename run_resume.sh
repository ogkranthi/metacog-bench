#!/bin/bash
# Resumes the unfinished runs. Safe to stop and run again.
cd "$(dirname "$0")" || exit 1
printf 'Gemini key (hidden): '; read -rs GEMINI_KEY; echo
printf 'Groq key (hidden): '; read -rs GROQ_KEY; echo
mkdir -p logs
G=https://generativelanguage.googleapis.com/v1beta/openai/
Q=https://api.groq.com/openai/v1
job() {  # key, base URL, model, wording, log name, script, runs (default 1)
  until METACOG_API_KEY="$1" METACOG_BASE_URL="$2" METACOG_MODEL="$3" METACOG_ELICIT="$4" METACOG_RUNS="${7:-1}" \
      .venv/bin/python -u "$6" >> "logs/$5.log" 2>&1; do
    echo "Waiting 15 min..." >> "logs/$5.log"; sleep 900
  done
  echo "$5 finished"
}
trap 'kill 0' INT TERM
job "$GEMINI_KEY" $G gemini-3.1-flash-lite bet feedback_gemini run_matched_feedback.py &
job "$GEMINI_KEY" $G gemini-3.1-flash-lite probability prob_gemini run_reply_format_experiment.py &
job "$GROQ_KEY" $Q qwen/qwen3.8-27b bet qwen run_reply_format_experiment.py &
job "$GROQ_KEY" $Q openai/gpt-oss-20b bet gptoss20b run_reply_format_experiment.py &
job "$GROQ_KEY" $Q openai/gpt-oss-120b bet repeat_gptoss run_reply_format_experiment.py 2 &
echo "Running. Progress is in the logs folder."
wait
echo "ALL DONE"
