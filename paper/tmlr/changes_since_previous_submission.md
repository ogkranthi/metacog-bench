# Changes since the previous submission

Previous submission: https://openreview.net/forum?id=ayRu5RL4Hb

The paper is now an audit of the earlier benchmark, not a presentation of it.

- Scoring rebuilt. Unreadable replies count as unanswered, and every prompt and reply from the new runs is saved.
- Wrong answer keys and faulty items corrected, and listed.
- Fixed replies run through the old scorers to show what they accept.
- 120 questions of graded difficulty added, with answers computed in code.
- A controlled test of the reply format on eight models, seven run twice, replaces the earlier explanation of the gaps between models.
- No free-text scores are reported, because the model graders have not been validated against human labels.
- Scoring code of four published studies checked.
- Appendices added on how the items were built and on example replies.
- Causal claims removed.

Still open: validation of the graders against human labels.

Also added: a re-analysis of the confidence values saved by the original runs (discrimination and Brier scores, with intervals).
Also added: control replies against all original scorers, paired intervals and corrected tests for the reply-format experiment, results by difficulty, and the exact prompts.

- Added a check of the rule-based scorers of twelve further benchmarks, selected under a rule written before reading their code, with the script and the excluded candidates.
- The comparison of the original runs now computes every measure on the same 29 items.
- Added a measurement on the released XSTest replies: its string-matching labels against its human labels.
- Strict answer matching: the first rebuilt scorer accepted negated or hedged answers. Both versions are now tested against the same attacks.
- The earlier 100-reply keyword audit is now described, with what it could not detect.
- XSTest: prior work by its authors is credited; safe and unsafe prompts are shown separately.
- Original runs: conditional on unchecked verdicts, with a label-error analysis and a leave-one-out constant baseline.
- Probability wording added for one model.

- Calibration, discrimination and metacognitive efficiency are now separated. The known-agent simulation is fully specified and reports how its result depends on the calibration estimator.
- All computed answers are verified by a second script.
- Added a difficulty-order check, confidence-update findings and the outcome categories for the probability wording.
- Equal-mass calibration error now keeps tied confidences together; the simulation paragraph is corrected.
- Added a matcher check on replies collected after the matching rules were fixed, a task-family breakdown of the format effect, and a shorter abstract.
- Fixed a reply-extraction fault (a closing reasoning tag without an opening tag hid the answer line). Nemotron working-format counts rise from 101 to 102 of 120 in two experiments.
- Added a table of replies collected after the matching rules were fixed, the Brier and AUROC population values, and accuracy over all attempts.
- Added the matched-feedback results (three models with complete data), exact model identifiers, and a note that the aspirin key was a naming-standard correction.
- The matched-feedback reading now rests on the comparison with the no-suggestion arm; the planned adoption difference is reported as descriptive, with per-arm counts and missing replies.
- Added the exact feedback messages, bounds for missing answers, a statement that strict matching rarely changed scores on collected replies, and the published SycEval reference.
- Added Qwen4-35B to the reply-format and matched-feedback tests, updated the post-freeze matching table, stated which runs failed or are incomplete, and corrected the Nemotron paired counts from 71/1 to 70/0.
- Added a test of the reasoning-effort setting on three models and the same format comparison on 120 factual questions, both planned before running.
- Added how the ranking of models changes between formats, one figure, every run with counts and paired intervals, missing replies shown apart from wrong ones, and a table of deployments.
- Matched-feedback results now cover five models; probability wording covers two.
- Moved matcher tests and difficulty tables to appendices; added the checksum of the audited runner script.
- The paper now leads with the effect of the reply instruction, under a new title. A new table shows confidence under both instructions: for the three models with large gaps the mean bet did not fall with accuracy.
- Method now comes before results, and the audit of the earlier benchmark follows the main result. The known-agent simulation and several detailed tables moved to appendices.
- Added how often a bet of 95 or more was right under each instruction, calibration on questions readable under both, and confidence at each reasoning effort.
- Stated that the output limit differed between efforts and bounded its effect, that empty high-effort replies had exhausted the limit, and that empty replies were retried.
- Related work on reasoning budgets and calibration added. The factual result is worded as no large difference observed, not as equivalence.
- Added three controlled checks on Qwen3.8 (same output limit on the same day, probability wording, thinking without visible working), with conditions written down before the runs.
- Added paired bets on the questions that are wrong with a direct answer and right with working, the effect of a fixed acceptance rule under each instruction, the interaction of reasoning effort with the instruction at one output limit, first-attempt counts at high effort, and readable denominators.
- Corrected one confidence interval in the text and the statement on difficulty levels, and updated five references to their published versions.
- Added a replication on 60 newly generated questions, with expectations recorded before any reply, and filled the two missing high-effort replies.
