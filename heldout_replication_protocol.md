# Held-out replication on Qwen3.8-27B (written before any reply was collected)

Items: tasks/metacog_tasks_heldout.json, 60 new items from the same generator with new seeds.
Fixed: provider (Groq), model identifier, temperature 0.7, output limit 8192, the same retry rule,
the strict matcher. One run per condition.
Conditions: default and high reasoning effort, each with the direct and the working instruction.

Expected: (1) at default effort, direct accuracy is at least 30 points below working accuracy;
(2) mean bet stays at 95 or more under both instructions; (3) at high effort the gap is under 10 points.
All outcomes are reported, including unreadable and empty replies.
