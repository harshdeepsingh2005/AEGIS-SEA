"""Generate additional verified publication figures for Papers 1, 2, and 3 from saved CSVs."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .plot_style import PALETTE, apply_pub_style, savefig_pub


def make_paper1_extended():
    apply_pub_style()
    out = Path("reports/figures")
    out.mkdir(parents=True, exist_ok=True)
    cv = pd.read_csv("data/processed/spatial_cv_summary.csv")

    # Fig 5: 2x vs 4x Resolution Degradation Curves
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.8), sharey=True, constrained_layout=True)
    for ax, reg, title in zip(axes, ["ANS", "NER"], ["Afanasy Nikitin Seamount (ANS)", "Ninety East Ridge (NER)"]):
        sub = cv[cv["region"] == reg].set_index("condition")
        x = np.array([1, 2, 4])
        c_y = [1.0, sub.loc["res_deg_2x", "comb_spearman_mean"], sub.loc["res_deg_4x", "comb_spearman_mean"]]
        c_e = [0.0, sub.loc["res_deg_2x", "comb_spearman_ci95"], sub.loc["res_deg_4x", "comb_spearman_ci95"]]
        l_y = [1.0, sub.loc["res_deg_2x", "late_spearman_mean"], sub.loc["res_deg_4x", "late_spearman_mean"]]
        l_e = [0.0, sub.loc["res_deg_2x", "late_spearman_ci95"], sub.loc["res_deg_4x", "late_spearman_ci95"]]
        ax.errorbar(x, c_y, yerr=c_e, marker="o", capsize=3.5, label="Combined PCA", color=PALETTE["comb"], linewidth=1.6)
        ax.errorbar(x, l_y, yerr=l_e, marker="s", capsize=3.5, label="Late-Fusion PCA", color=PALETTE["late"], linewidth=1.6)
        ax.set_xticks(x)
        ax.set_xticklabels(["Clean ($1\\times$)", "$2\\times$ Coarsened", "$4\\times$ Coarsened"])
        ax.set_ylim(0.85, 1.02)
        ax.set_title(title)
        ax.set_ylabel("Spearman $\\rho$ vs. Clean")
        ax.legend(frameon=False, loc="lower left")
    savefig_pub(fig, out / "fig5_resolution_degradation_curves.png")

    # Fig 6: E14 Environmental Strata
    st = pd.read_csv("data/processed/environmental_strata.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.0), sharey=True, constrained_layout=True)
    short = {
        "flat_abyssal_slope_lt50": "Flat Abyssal\n(<50% slope)",
        "moderate_flank_slope_50_85": "Mod. Flank\n(50-85% slope)",
        "steep_scarp_slope_top15": "Steep Scarp\n(Top 15% slope)",
        "deep_basin_depth_lt75": "Deep Basin\n(<75% elev.)",
        "shallow_edifice_depth_top25": "Shallow Edifice\n(Top 25% elev.)",
    }
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = st[st["region"] == reg]
        x = np.arange(len(sub))
        w = 0.35
        ax.bar(x - w / 2, sub["noise_0.20_spearman"], width=w, label="Noise ($\\sigma=0.20$)", color=PALETTE["blue"])
        ax.bar(x + w / 2, sub["bathy_missing_spearman"], width=w, label="Bathymetry Missing", color=PALETTE["late"])
        ax.set_xticks(x)
        ax.set_xticklabels([short[s] for s in sub["stratum"]], fontsize=7.5)
        ax.set_ylim(0, 1.1)
        ax.set_title(f"{reg}: Environmental Strata Stability")
        ax.set_ylabel("Spearman $\\rho$ vs. Clean")
        ax.legend(frameon=False, loc="upper left")
    savefig_pub(fig, out / "fig6_environmental_strata.png")


def make_paper2_extended():
    apply_pub_style()
    out = Path("experiments/paper_02_adversarial/figures")
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv("experiments/paper_02_adversarial/results/adversarial_benchmark.csv")

    fig, ax = plt.subplots(figsize=(7.0, 4.2), constrained_layout=True)
    for model, color, marker in [("Combined_PCA", PALETTE["comb"], "o"), ("Late_Fusion", PALETTE["late"], "s"), ("IsolationForest", PALETTE["iso"], "^")]:
        sub = df[df["model"] == model]
        ax.scatter(sub["spearman_vs_clean"], sub["top_5pct_suppression_rate"], c=color, marker=marker, s=55, label=model.replace("_", " "), alpha=0.88)
    ax.set_xlabel("Spearman $\\rho$ vs. Clean")
    ax.set_ylabel("Top-5% Anomaly Suppression Rate")
    ax.set_title("Global Rank Stability vs. Top-5% Suppression Trade-off")
    ax.legend(frameon=False)
    savefig_pub(fig, out / "fig_p2_tradeoff.png")

    ae = pd.read_csv("data/processed/ae_and_uncertainty.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.8), constrained_layout=True)
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = ae[(ae["region"] == reg) & (ae["condition"] == "noise_0.20")]
        x = np.arange(len(sub))
        ax.bar(x - 0.18, sub["spearman_vs_clean"], width=0.35, label="Noise Spearman $\\rho$", color=PALETTE["blue"])
        ax.bar(x + 0.18, sub["mean_ensemble_std"], width=0.35, label="3-Seed Ensemble Std", color=PALETTE["purple"])
        ax.set_xticks(x)
        ax.set_xticklabels(sub["model"], fontsize=7.5, rotation=12)
        ax.set_title(f"{reg}: Autoencoder and Defense C")
        ax.legend(frameon=False)
    savefig_pub(fig, out / "fig_p2_ae_defense_c.png")


def make_paper3_extended():
    apply_pub_style()
    out = Path("experiments/paper_03_geological/figures")
    out.mkdir(parents=True, exist_ok=True)
    sens = pd.read_csv("experiments/paper_03_geological/results/threshold_sensitivity.csv")
    clu = pd.read_csv("experiments/paper_03_geological/results/anomaly_clusters.csv")

    fig, ax = plt.subplots(figsize=(7.5, 4.0), constrained_layout=True)
    reg_colors = [PALETTE["comb"], PALETTE["late"], PALETTE["iso"], PALETTE["blue"], PALETTE["amber"], PALETTE["purple"]]
    for (reg, marker), col in zip([("ANS", "o"), ("NER", "s"), ("CARL", "^"), ("CHAG", "D"), ("BROK", "v"), ("RTJ", "P")], reg_colors):
        sub = sens[sens["region"] == reg]
        ax.plot(sub["top_fraction"] * 100, sub["coherent_clusters_ge10"], marker=marker, color=col, linewidth=1.6, label=reg)
    ax.set_xlabel("Top Anomaly Threshold (%)")
    ax.set_ylabel("Coherent Clusters ($\\geq 10$ cells)")
    ax.set_title("Threshold Sensitivity Across Six Indian Ocean Regions")
    ax.legend(frameon=False, ncol=3)
    savefig_pub(fig, out / "fig_p3_sensitivity.png")

    fig, ax = plt.subplots(figsize=(7.8, 4.3), constrained_layout=True)
    colors = {"both": PALETTE["late"], "bathymetry_only": PALETTE["blue"], "gravity_only": PALETTE["purple"], "derivative_driven": PALETTE["comb"]}
    for sup, c in colors.items():
        sub = clu[clu["modality_support"] == sup]
        if len(sub):
            ax.scatter(sub["relief_m"], sub["mean_gravity_mGal"], c=c, s=sub["n_cells"] * 2.5 + 20, alpha=0.85, label=sup.replace("_", " "))
    ax.axhline(0, color="#333333", linewidth=0.7, linestyle="--")
    ax.set_xlabel("Cluster Bathymetric Relief (m)")
    ax.set_ylabel("Cluster Mean Free-Air Gravity (mGal)")
    ax.set_title("Geomorphic and Gravity Signature of Top-1% Clusters (6 Regions)")
    ax.legend(frameon=False)
    savefig_pub(fig, out / "fig_p3_geomorphology.png")


def main():
    make_paper1_extended()
    make_paper2_extended()
    make_paper3_extended()
    print("Generated all extended figures for Papers 1, 2, and 3.")


if __name__ == "__main__":
    main()

