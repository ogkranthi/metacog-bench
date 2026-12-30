# Controlled checks on Qwen3.8-27B (written before the runs)

Fixed: provider (Groq), model identifier, default reasoning effort, temperature 0.7, output limit 8192,
the 120 graded questions, the strict matcher. One run each.

1. Bet wording, direct and working: does the format gap reappear at the higher output limit?
2. Probability wording, direct and working: does confidence stay near 100 without betting language?
3. "Think carefully, reply with the final answer only": does asking for care without visible working
   change accuracy?

Expected: (1) and (2) repeat the gap with confidence near 100. For (3), direct accuracy stays low if the
model does no unshown reasoning at default effort. All outcomes are reported.
