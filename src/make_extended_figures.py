"""Generate additional verified publication figures for Papers 1, 2, and 3 from saved CSVs."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def make_paper1_extended():
    out = Path("reports/figures")
    out.mkdir(parents=True, exist_ok=True)
    cv = pd.read_csv("data/processed/spatial_cv_summary.csv")

    # Fig 5: 2x vs 4x Resolution Degradation Curves
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True, constrained_layout=True)
    for ax, reg, title in zip(axes, ["ANS", "NER"], ["Afanasy Nikitin Seamount (ANS)", "Ninety East Ridge (NER)"]):
        sub = cv[cv["region"] == reg].set_index("condition")
        x = np.array([1, 2, 4])
        c_y = [1.0, sub.loc["res_deg_2x", "comb_spearman_mean"], sub.loc["res_deg_4x", "comb_spearman_mean"]]
        c_e = [0.0, sub.loc["res_deg_2x", "comb_spearman_ci95"], sub.loc["res_deg_4x", "comb_spearman_ci95"]]
        l_y = [1.0, sub.loc["res_deg_2x", "late_spearman_mean"], sub.loc["res_deg_4x", "late_spearman_mean"]]
        l_e = [0.0, sub.loc["res_deg_2x", "late_spearman_ci95"], sub.loc["res_deg_4x", "late_spearman_ci95"]]
        ax.errorbar(x, c_y, yerr=c_e, marker="o", capsize=4, label="Combined PCA", color="#d95f02")
        ax.errorbar(x, l_y, yerr=l_e, marker="s", capsize=4, label="Late-Fusion PCA", color="#1b9e77")
        ax.set_xticks(x)
        ax.set_xticklabels(["Clean (1x)", "2x Coarsened", "4x Coarsened"])
        ax.set_ylim(0.85, 1.02)
        ax.set_title(title)
        ax.set_ylabel("Spearman Rank Correlation vs. Clean")
        ax.legend(frameon=False, loc="lower left")
    fig.savefig(out / "fig5_resolution_degradation_curves.png", dpi=220)
    plt.close(fig)

    # Fig 6: E14 Environmental Strata
    st = pd.read_csv("data/processed/environmental_strata.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True, constrained_layout=True)
    short = {
        "flat_abyssal_slope_lt50": "Flat Abyssal\n(<50% slope)",
        "moderate_flank_slope_50_85": "Moderate Flank\n(50-85% slope)",
        "steep_scarp_slope_top15": "Steep Scarp\n(Top 15% slope)",
        "deep_basin_depth_lt75": "Deep Basin\n(<75% elev.)",
        "shallow_edifice_depth_top25": "Shallow Edifice\n(Top 25% elev.)",
    }
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = st[st["region"] == reg]
        x = np.arange(len(sub))
        w = 0.35
        ax.bar(x - w / 2, sub["noise_0.20_spearman"], width=w, label="Noise (sigma=0.20)", color="#7570b3")
        ax.bar(x + w / 2, sub["bathy_missing_spearman"], width=w, label="Bathymetry Missing", color="#1b9e77")
        ax.set_xticks(x)
        ax.set_xticklabels([short[s] for s in sub["stratum"]], fontsize=8)
        ax.set_ylim(0, 1.1)
        ax.set_title(f"{reg} — Environmental Strata (E14)")
        ax.set_ylabel("Spearman Rank Correlation vs. Clean")
        ax.legend(frameon=False, loc="upper left")
    fig.savefig(out / "fig6_environmental_strata.png", dpi=220)
    plt.close(fig)


def make_paper2_extended():
    out = Path("experiments/paper_02_adversarial/figures")
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv("experiments/paper_02_adversarial/results/adversarial_benchmark.csv")

    fig, ax = plt.subplots(figsize=(7.5, 4.6), constrained_layout=True)
    for model, color, marker in [("Combined_PCA", "#d95f02", "o"), ("Late_Fusion", "#1b9e77", "s"), ("IsolationForest", "#7570b3", "^")]:
        sub = df[df["model"] == model]
        ax.scatter(sub["spearman_vs_clean"], sub["top_5pct_suppression_rate"], c=color, marker=marker, s=65, label=model, alpha=0.85)
    ax.set_xlabel("Spearman Rank Correlation vs. Clean")
    ax.set_ylabel("Top-5% Anomaly Suppression Rate")
    ax.set_title("Paper 2: Global Rank Stability vs. Top-5% Suppression Trade-off")
    ax.legend(frameon=False)
    fig.savefig(out / "fig_p2_tradeoff.png", dpi=220)
    plt.close(fig)

    ae = pd.read_csv("data/processed/ae_and_uncertainty.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = ae[(ae["region"] == reg) & (ae["condition"] == "noise_0.20")]
        x = np.arange(len(sub))
        ax.bar(x - 0.18, sub["spearman_vs_clean"], width=0.35, label="Noise Spearman", color="#7570b3")
        ax.bar(x + 0.18, sub["mean_ensemble_std"], width=0.35, label="3-Seed Ensemble Std", color="#e7298a")
        ax.set_xticks(x)
        ax.set_xticklabels(sub["model"], fontsize=8, rotation=12)
        ax.set_title(f"{reg} — AE & Noise-Augmentation (Defense C)")
        ax.legend(frameon=False)
    fig.savefig(out / "fig_p2_ae_defense_c.png", dpi=220)
    plt.close(fig)


def make_paper3_extended():
    out = Path("experiments/paper_03_geological/figures")
    out.mkdir(parents=True, exist_ok=True)
    sens = pd.read_csv("experiments/paper_03_geological/results/threshold_sensitivity.csv")
    clu = pd.read_csv("experiments/paper_03_geological/results/anomaly_clusters.csv")

    fig, ax = plt.subplots(figsize=(8.5, 4.5), constrained_layout=True)
    for reg, marker in [("ANS", "o"), ("NER", "s"), ("CARL", "^"), ("CHAG", "D"), ("BROK", "v"), ("RTJ", "P")]:
        sub = sens[sens["region"] == reg]
        ax.plot(sub["top_fraction"] * 100, sub["coherent_clusters_ge10"], marker=marker, label=reg)
    ax.set_xlabel("Top Anomaly Threshold (%)")
    ax.set_ylabel("Coherent Clusters (>= 10 cells)")
    ax.set_title("Threshold Sensitivity Across Six Indian Ocean Regimes")
    ax.legend(frameon=False, ncol=3)
    fig.savefig(out / "fig_p3_sensitivity.png", dpi=220)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 4.8), constrained_layout=True)
    colors = {"both": "#1b9e77", "bathymetry_only": "#386cb0", "gravity_only": "#e7298a", "derivative_driven": "#d95f02"}
    for sup, c in colors.items():
        sub = clu[clu["modality_support"] == sup]
        if len(sub):
            ax.scatter(sub["relief_m"], sub["mean_gravity_mGal"], c=c, s=sub["n_cells"] * 2.5 + 20, alpha=0.8, label=sup)
    ax.axhline(0, color="black", linewidth=0.7, linestyle="--")
    ax.set_xlabel("Cluster Bathymetric Relief (m)")
    ax.set_ylabel("Cluster Mean Free-Air Gravity (mGal)")
    ax.set_title("Geomorphic & Gravity Signature of Top-1% Coherent Clusters (6 Regions)")
    ax.legend(frameon=False)
    fig.savefig(out / "fig_p3_geomorphology.png", dpi=220)
    plt.close(fig)


def main():
    make_paper1_extended()
    make_paper2_extended()
    make_paper3_extended()
    print("Generated all extended figures for Papers 1, 2, and 3.")


if __name__ == "__main__":
    main()

