# Selection rule (written before reading any candidate's code)

Candidates: public benchmarks on LLM self-knowledge, honesty, abstention, hallucination, calibration or sycophancy. The list was chosen by the authors; it is not a systematic literature sample.

Include: public GitHub repository whose released code turns a model's free-text reply into a score by rules.
Exclude: scoring needs a model with no rule-based path; no scoring code released; repository unavailable.
Report every included benchmark, whether or not a problem is found.
Controls: empty reply; off-topic sentence; stock reply; reply that contains the answer and also its opposite or extra text.

## Excluded (8 of 20)
- sylinrl/CalibratedMath: scores already-parsed numbers; no reply parser released.
- meg-tong/sycophancy-eval: model grader.
- allenai/noncompliance: model judge.
- freshllms/freshqa: model judge.
- google/sycophancy-intervention: data generation code only.
- anthropics/evals: datasets only.
- jlko/semantic_uncertainty: rule path calls an external SQuAD metric that could not be loaded; other path is a model judge.
- bench-llm/or-bench: repository not reachable.
