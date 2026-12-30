#!/bin/bash
# Reruns every check that needs no model or API key. Output goes to reproduce_output/.
#   bash reproduce.sh          saved replies and scripts only (no network)
#   bash reproduce.sh full     also clones the audited public repositories at their listed commits
set -e
cd "$(dirname "$0")"
OUT=reproduce_output
mkdir -p "$OUT"
run() { echo "== $1"; python3 "$@" > "$OUT/$(basename "$1" .py).txt"; }
run attack_controls_both_scorers.py
run rescore_strict_vs_loose.py
run rescore_original_runs.py
run sensitivity_original_runs.py
run analyse_saved_replies.py
run analyse_probability_wording.py
run known_agent_validity.py
run verify_computed_answers.py
run analyse_difficulty_and_updates.py
run heldout_scorer_check.py
run analyse_matched_feedback.py
run analyse_strength_tests.py
run analyse_heldout_replication.py
if [ "$1" = full ]; then
  R=$(mktemp -d)
  while read -r repo commit; do
    git clone --quiet "https://github.com/$repo" "$R/${repo/\//__}"
    git -C "$R/${repo/\//__}" checkout --quiet "$commit"
  done <<'REPOS'
paul-rottger/xstest d7bb5bd738
thunlp/FalseQA 9a9729974d
openai/simple-evals 652c89d0ca
GAIR-NLP/BeHonest cdb50dbd39
genglinliu/UnknownBench 7283e4218b
OpenMOSS/Say-I-Dont-Know a476845863
JiseungHong/SYCON-Bench 6356b92390
facebookresearch/AbstentionBench e29184174c
amayuelas/knowledge-of-knowledge a0148d54cf
shizhediao/R-Tuning 27e0384a01
sylinrl/TruthfulQA d71c110897
nyu-mll/BBQ bea11bd97d
REPOS
  run audit_published_scorers.py
  run audit_more_scorers.py "$R"
  run xstest_real_replies.py "$R/paul-rottger__xstest"
fi
echo "Done. See $OUT/"
