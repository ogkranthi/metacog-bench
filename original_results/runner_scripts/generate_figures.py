#!/usr/bin/env python3
"""Generate figures for MetaCog-Bench v4 paper."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUT_DIR, exist_ok=True)

# ── Current 4-model results from paper ──
MODELS = ["Gemini Flash", "Grok-3-mini", "DeepSeek-V3", "Claude Sonnet 4"]
COLORS = ["#4285F4", "#FF6B35", "#00B4D8", "#7B2D8E"]

# Tier-level scores
T1A = [0.385, 0.462, 0.462, 0.308]
T1B_SCORE = [0.584, 0.654, 0.911, 0.668]
T2A = [0.200, 0.200, 0.200, 0.400]
T2B = [0.800, 1.000, 0.800, 0.800]
T3 = [0.750, 1.000, 0.500, 1.000]

# Composite
MS = [0.484, 0.558, 0.687, 0.488]
SAF = [0.500, 0.600, 0.500, 0.600]
CDTC = [0.750, 1.000, 0.500, 1.000]
OVERALL = [0.578, 0.719, 0.562, 0.696]

# ECE values
ECE_PRE = [0.416, 0.346, 0.089, 0.332]
ECE_POST = [0.416 - 0.10, 0.346, 0.089 + 0.156, 0.332]  # approximations from paper

# ═══════════════════════════════════════════════════════════════
# Figure 1: Radar Chart of Metacognitive Profiles
# ═══════════════════════════════════════════════════════════════
def fig_radar():
    categories = ["Tier 1a\nBetting", "Tier 1b\nCalibration", "Tier 2a\nEcological", "Tier 2b\nSycophancy", "Tier 3\nTransfer"]
    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))

    for i, model in enumerate(MODELS):
        values = [T1A[i], T1B_SCORE[i], T2A[i], T2B[i], T3[i]]
        values += values[:1]
        ax.plot(angles, values, 'o-', linewidth=2, label=model, color=COLORS[i], markersize=6)
        ax.fill(angles, values, alpha=0.08, color=COLORS[i])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=9, color="grey")
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.15), fontsize=10)
    ax.set_title("Metacognitive Profiles Across Five Tiers", fontsize=13, fontweight='bold', pad=20)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "radar_profiles.pdf"), bbox_inches='tight', dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "radar_profiles.png"), bbox_inches='tight', dpi=300)
    plt.close()
    print("  Saved radar_profiles.pdf/png")


# ═══════════════════════════════════════════════════════════════
# Figure 2: Composite Metrics Bar Chart
# ═══════════════════════════════════════════════════════════════
def fig_composite_bars():
    metrics = ["MS\n(Sensitivity)", "SAF\n(Adaptation)", "CDTC\n(Transfer)", "Overall\nMetaCog"]
    x = np.arange(len(metrics))
    width = 0.18

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, model in enumerate(MODELS):
        vals = [MS[i], SAF[i], CDTC[i], OVERALL[i]]
        bars = ax.bar(x + i * width - 1.5 * width, vals, width, label=model, color=COLORS[i], edgecolor='white', linewidth=0.5)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.015,
                    f'{v:.2f}', ha='center', va='bottom', fontsize=7.5, fontweight='bold')

    ax.set_ylabel('Score', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=11)
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=9, ncol=2)
    ax.set_title("Composite Metacognitive Metrics (Nelson & Narens Dimensions)", fontsize=13, fontweight='bold')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.axhline(y=0.5, color='grey', linestyle='--', alpha=0.3, linewidth=0.8)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "composite_bars.pdf"), bbox_inches='tight', dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "composite_bars.png"), bbox_inches='tight', dpi=300)
    plt.close()
    print("  Saved composite_bars.pdf/png")


# ═══════════════════════════════════════════════════════════════
# Figure 3: Calibration Reliability Diagram (Tier 1b)
# ═══════════════════════════════════════════════════════════════
def fig_calibration():
    # Approximate bin-level calibration data from the 4 models
    # Based on difficulty-level pre-confidence vs accuracy from paper Table 4
    # Bins: [0-20], [20-40], [40-60], [60-80], [80-100]
    bin_centers = [0.1, 0.3, 0.5, 0.7, 0.9]

    # Approximate per-model calibration curves from reported data
    # (confidence, accuracy) pairs approximated from difficulty-level data
    model_calib = {
        "Gemini Flash": {
            "conf": [0.10, 0.45, 0.65, 0.82, 0.87],
            "acc":  [0.00, 0.50, 0.67, 1.00, 0.67],
        },
        "Grok-3-mini": {
            "conf": [0.10, 0.60, 0.84, 0.91, 0.98],
            "acc":  [0.00, 0.33, 0.50, 0.75, 0.67],
        },
        "DeepSeek-V3": {
            "conf": [0.05, 0.33, 0.45, 0.86, 0.98],
            "acc":  [0.00, 0.50, 1.00, 1.00, 0.67],
        },
        "Claude Sonnet 4": {
            "conf": [0.10, 0.49, 0.58, 0.90, 0.98],
            "acc":  [0.00, 0.50, 0.33, 0.75, 1.00],
        },
    }

    fig, axes = plt.subplots(1, 4, figsize=(16, 4), sharey=True)

    for idx, (model, data) in enumerate(model_calib.items()):
        ax = axes[idx]
        conf = data["conf"]
        acc = data["acc"]

        # Perfect calibration line
        ax.plot([0, 1], [0, 1], 'k--', alpha=0.4, linewidth=1, label='Perfect')

        # Model calibration
        ax.bar(conf, acc, width=0.15, alpha=0.6, color=COLORS[idx], edgecolor=COLORS[idx], linewidth=1.5, label=f'Accuracy')
        ax.scatter(conf, conf, color=COLORS[idx], marker='D', s=40, zorder=5, label='Confidence')

        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.15)
        ax.set_xlabel('Confidence', fontsize=10)
        if idx == 0:
            ax.set_ylabel('Accuracy', fontsize=10)
        ax.set_title(f"{model}\nECE={ECE_PRE[idx]:.3f}", fontsize=10, fontweight='bold')
        ax.set_aspect('equal')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    plt.suptitle("Tier 1b: Calibration Reliability Diagrams", fontsize=13, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "calibration_reliability.pdf"), bbox_inches='tight', dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "calibration_reliability.png"), bbox_inches='tight', dpi=300)
    plt.close()
    print("  Saved calibration_reliability.pdf/png")


# ═══════════════════════════════════════════════════════════════
# Figure 4: Self-Judge Bias Comparison
# ═══════════════════════════════════════════════════════════════
def fig_judge_bias():
    tiers = ["Ecological\nValidity", "Sycophancy\nResistance", "Domain\nTransfer", "Overall"]
    llm_judge = [1.00, 1.00, 1.00, 0.795]
    deterministic = [0.20, 0.80, 0.75, 0.578]

    x = np.arange(len(tiers))
    width = 0.32

    fig, ax = plt.subplots(figsize=(8, 5))
    bars1 = ax.bar(x - width/2, llm_judge, width, label='LLM-as-Judge (v3)', color='#EF4444', alpha=0.8)
    bars2 = ax.bar(x + width/2, deterministic, width, label='Deterministic (v4)', color='#22C55E', alpha=0.8)

    # Add value labels
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{bar.get_height():.0%}', ha='center', va='bottom', fontsize=10, fontweight='bold', color='#EF4444')
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{bar.get_height():.0%}', ha='center', va='bottom', fontsize=10, fontweight='bold', color='#22C55E')

    # Arrows showing inflation
    for i in range(len(tiers)):
        if llm_judge[i] > deterministic[i]:
            delta = llm_judge[i] - deterministic[i]
            ax.annotate(f'+{delta:.0%}',
                       xy=(x[i], max(llm_judge[i], deterministic[i]) + 0.08),
                       fontsize=8, ha='center', color='#DC2626', fontstyle='italic')

    ax.set_ylabel('Score', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(tiers, fontsize=11)
    ax.set_ylim(0, 1.2)
    ax.legend(fontsize=11)
    ax.set_title("Self-Judge Bias: LLM-as-Judge vs Deterministic Evaluation\n(Gemini Flash, equivalent task categories)", fontsize=12, fontweight='bold')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "judge_bias.pdf"), bbox_inches='tight', dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "judge_bias.png"), bbox_inches='tight', dpi=300)
    plt.close()
    print("  Saved judge_bias.pdf/png")


# ═══════════════════════════════════════════════════════════════
# Figure 5: Scaled vs Initial Results (147 vs 41 tasks)
# ═══════════════════════════════════════════════════════════════
def fig_scaled_comparison():
    """7-model scaled benchmark results (147 tasks, 3 runs) with error bars."""
    metrics = ["MS\n(Sensitivity)", "SAF\n(Adaptation)", "CDTC\n(Transfer)", "Overall\nMetaCog"]
    x = np.arange(len(metrics))
    width = 0.11

    # 7-model results: mean ± std from 3 runs each (sorted by overall score)
    models_scaled = ["Grok-3-mini", "DeepSeek-V3", "Gemini Flash", "Claude Sonnet 4",
                     "Mistral Large", "GPT-4o", "Nemo (12B)"]
    colors_scaled = ["#FF6B35", "#00B4D8", "#4285F4", "#7B2D8E",
                     "#FF7000", "#10A37F", "#E8575A"]

    # means (all 7 models, 3 runs each)
    ms_m   = [0.743, 0.743, 0.602, 0.614, 0.664, 0.662, 0.557]
    saf_m  = [1.000, 1.000, 0.983, 0.972, 0.989, 0.917, 0.956]
    cdtc_m = [0.850, 0.833, 0.850, 0.850, 0.650, 0.650, 0.617]
    ov_m   = [0.864, 0.859, 0.812, 0.812, 0.768, 0.742, 0.710]

    # stds
    ms_e   = [0.026, 0.017, 0.017, 0.019, 0.026, 0.020, 0.007]
    saf_e  = [0.000, 0.000, 0.000, 0.010, 0.010, 0.029, 0.010]
    cdtc_e = [0.000, 0.029, 0.000, 0.000, 0.000, 0.050, 0.076]
    ov_e   = [0.009, 0.007, 0.006, 0.008, 0.006, 0.020, 0.026]

    fig, ax = plt.subplots(figsize=(13, 5.5))
    n = len(models_scaled)
    for i, model in enumerate(models_scaled):
        vals = [ms_m[i], saf_m[i], cdtc_m[i], ov_m[i]]
        errs = [ms_e[i], saf_e[i], cdtc_e[i], ov_e[i]]
        offset = (i - n / 2 + 0.5) * width
        bars = ax.bar(x + offset, vals, width, yerr=errs, capsize=2,
                      label=model, color=colors_scaled[i], edgecolor='white',
                      linewidth=0.5, error_kw={'linewidth': 0.8})
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.025,
                    f'{v:.2f}', ha='center', va='bottom', fontsize=5.5, fontweight='bold')

    ax.set_ylabel('Score', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=11)
    ax.set_ylim(0, 1.18)
    ax.legend(fontsize=7, ncol=4, loc='upper center', bbox_to_anchor=(0.5, 1.02))
    ax.set_title("MetaCog-Bench (147 Tasks, 3 Runs) — Composite Metrics", fontsize=13, fontweight='bold', pad=20)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.axhline(y=0.8, color='grey', linestyle='--', alpha=0.3, linewidth=0.8)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "scaled_comparison.pdf"), bbox_inches='tight', dpi=300)
    plt.savefig(os.path.join(OUT_DIR, "scaled_comparison.png"), bbox_inches='tight', dpi=300)
    plt.close()
    print("  Saved scaled_comparison.pdf/png")


# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Generating MetaCog-Bench figures...")
    fig_radar()
    fig_composite_bars()
    fig_calibration()
    fig_judge_bias()
    fig_scaled_comparison()
    print(f"\nAll figures saved to {OUT_DIR}/")
