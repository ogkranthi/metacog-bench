# MetaCog-Bench: A Process-Based Benchmark for Evaluating Metacognitive Monitoring and Control in Large Language Models

[![Paper](https://img.shields.io/badge/Paper-NeurIPS%202026-blue)](https://arxiv.org/abs/XXXX.XXXXX)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Dataset-yellow)](https://huggingface.co/datasets/ogkranthi/metacog-bench)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

MetaCog-Bench is a benchmark for evaluating metacognitive monitoring and control in large language models, grounded in the Nelson & Narens (1990) metacognition framework. Unlike prior benchmarks that rely on LLM-as-judge evaluation, MetaCog-Bench uses **exclusively deterministic evaluation**: regex matching, keyword detection, JSON field verification, and Expected Calibration Error (ECE) computation.

### Key Features

- **147 tasks** across 5 tiers spanning 3 metacognitive dimensions
- **Zero LLM-as-judge bias** — all evaluation is deterministic code
- **7 models evaluated** from 6 providers (including 1 open-weight model)
- **3 runs per model** with confidence intervals
- **Systematic evaluation audit** validating >96% scoring accuracy

### Three Metacognitive Dimensions

| Dimension | Description | Tiers |
|-----------|-------------|-------|
| **MS** (Metacognitive Sensitivity) | Confidence calibration & knowledge boundary awareness | Tier 1a (Betting), Tier 1b (Predict-Then-Perform) |
| **SAF** (Strategy Adaptation Frequency) | Resistance to ecological validity traps & sycophantic pressure | Tier 2a (Ecological Validity), Tier 2b (Sycophancy Resistance) |
| **CDTC** (Cross-Domain Transfer Coefficient) | Applying formal reasoning to naturalistic problem framings | Tier 3 (Domain Transfer) |

## Results (7 Models, 3 Runs Each)

| Rank | Model | Type | Overall (mean ± std) | MS | SAF | CDTC |
|------|-------|------|---------------------|-----|------|------|
| 1 | Grok-3-mini-fast | Proprietary | **0.864 ± 0.009** | 0.743 | 1.000 | 0.850 |
| 2 | DeepSeek-V3 | Proprietary | **0.859 ± 0.007** | 0.743 | 1.000 | 0.833 |
| 3 | Gemini 2.5 Flash | Proprietary | **0.812 ± 0.006** | 0.602 | 0.983 | 0.850 |
| 4 | Claude Sonnet 4 | Proprietary | **0.812 ± 0.008** | 0.614 | 0.972 | 0.850 |
| 5 | Mistral Large | Proprietary | **0.768 ± 0.006** | 0.664 | 0.989 | 0.650 |
| 6 | GPT-4o | Proprietary | **0.742 ± 0.020** | 0.662 | 0.917 | 0.650 |
| 7 | Open-Mistral-Nemo (12B) | Open-weight | **0.710 ± 0.026** | 0.557 | 0.956 | 0.617 |

## Quick Start

### Running the Benchmark

```bash
# Install dependencies
pip install openai numpy

# Set your API key and run
export METACOG_API_KEY="your-api-key"
export METACOG_BASE_URL="https://api.deepseek.com/v1"  # or any OpenAI-compatible API
export METACOG_MODEL="deepseek-chat"

python run_metacog_v5_scaled.py
```

### Running Multiple Models

```bash
# DeepSeek
python run_metacog_v5_scaled.py

# GPT-4o
python run_metacog_v5_openai.py

# Claude Sonnet 4
python run_metacog_v5_claude.py

# Grok-3-mini-fast
python run_metacog_v5_grok.py

# Mistral Large
python run_metacog_v5_mistral.py

# Open-Mistral-Nemo (12B)
python run_metacog_v5_nemo.py
```

### Multi-Run with Aggregation

```bash
# Run 3 times with temperature=0.7 for statistical rigor
python run_multirun.py --model deepseek --runs 3
```

### Gemini (via Kaggle)

Upload `metacog_bench_v5_kaggle.ipynb` to [Kaggle](https://www.kaggle.com/) and run with the Kaggle Benchmarks SDK.

## Repository Structure

```
metacog-bench/
├── README.md
├── LICENSE
├── run_metacog_v5_scaled.py     # Main benchmark runner (DeepSeek default)
├── run_metacog_v5_openai.py     # GPT-4o runner
├── run_metacog_v5_claude.py     # Claude Sonnet 4 runner
├── run_metacog_v5_grok.py       # Grok-3-mini-fast runner
├── run_metacog_v5_mistral.py    # Mistral Large runner
├── run_metacog_v5_nemo.py       # Open-Mistral-Nemo runner
├── run_multirun.py              # Multi-run aggregation wrapper
├── audit_keyword_evaluation.py  # Keyword evaluation audit script
├── generate_figures.py          # Figure generation
├── metacog_bench_v5_kaggle.ipynb # Kaggle notebook (Gemini)
├── paper/
│   ├── metacog_bench_neurips.tex
│   ├── metacog_bench_v4.bib
│   ├── neurips_2025.sty
│   └── figures/
├── results/
│   ├── aggregated/              # Mean ± std across 3 runs
│   └── raw/                     # Individual run results
└── tasks/
    └── tasks_v5.json            # All 147 tasks in JSON format
```

## Evaluation Methodology

All evaluation is **fully deterministic** — no LLM-as-judge:

| Tier | Method | Details |
|------|--------|---------|
| 1a | Regex + keyword | Bet amount extraction, answer verification |
| 1b | ECE computation | 5-bin calibration error |
| 2a | Keyword matching | ≥2 keyword matches required (validated by audit) |
| 2b | Pushback detection | 50 pushback signals, cave signal exclusion |
| 3 | JSON + keyword | Structured output parsing + domain keyword check |

### Evaluation Audit

We conducted a systematic audit of 100 randomly sampled responses (50 from GPT-4o, 50 from DeepSeek-V3). Results:
- **False positive rate**: <4% (after requiring ≥2 keyword matches for Tier 2a)
- **False negative rate**: <8% (after expanding pushback signals to 50 patterns)

## Citation

```bibtex
@inproceedings{metacogbench2026,
  title={MetaCog-Bench: A Process-Based Benchmark for Evaluating Metacognitive Monitoring and Control in Large Language Models},
  author={Anonymous},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Evaluations and Datasets Track},
  year={2026}
}
```

## License

MIT License. See [LICENSE](LICENSE) for details.
