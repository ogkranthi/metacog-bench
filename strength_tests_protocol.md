# Three added tests: plan, fixed before any run

All use the two reply instructions (direct, working), the betting prompt, temperature 0.7 and the strict matcher.
Unreadable or empty replies count as wrong and are reported.

1. Reasoning effort, graded questions. GPT-OSS-20B and GPT-OSS-120B at low and high effort; Qwen3.8-27B at
   high effort (its default run returned no reasoning tokens). Output limit 8192 tokens, recorded per reply.
   Expectation: if hidden reasoning explains why some models do well with a direct answer, direct-format
   accuracy falls at low effort for GPT-OSS and rises at high effort for Qwen3.8.
2. Repeat runs. A second run of the reply-format test for Qwen3.8-27B, GPT-OSS-20B and Qwen4-35B.
3. Factual questions. 120 PopQA questions (build_factual_tasks.py) on Qwen3.8-27B, GPT-OSS-20B,
   GPT-OSS-120B, Qwen4-35B and Gemini 3.1 Flash-Lite. Report accuracy, AUROC, ECE and the difference
   between formats, under strict matching and under contains-the-key. No direction is predicted.

Spending on paid calls is capped per job. A job that reaches its cap stops and is reported as incomplete.
