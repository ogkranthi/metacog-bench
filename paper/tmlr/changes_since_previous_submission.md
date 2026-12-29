# Changes since the previous submission

Previous submission: https://openreview.net/forum?id=ayRu5RL4Hb

The paper is now an audit of the earlier benchmark, not a presentation of it.

- Scoring rebuilt. Unreadable replies count as unanswered, and every prompt and reply from the new runs is saved.
- Wrong answer keys and faulty items corrected, and listed.
- Fixed replies run through the old scorers to show what they accept.
- 120 questions of graded difficulty added, with answers computed in code.
- A controlled test of the reply format on five models replaces the earlier explanation of the gaps between models.
- No free-text scores are reported, because the model graders have not been validated against human labels.
- Scoring code of four published studies checked.
- Appendices added on how the items were built and on example replies.
- Causal claims removed.

Still open: validation of the graders against human labels.

Also added: a re-analysis of the confidence values saved by the original runs (discrimination and Brier scores, with intervals).
