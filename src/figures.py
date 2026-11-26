"""Generate publication-quality figures for ANS & NER (maps, 5-block CV, and cross-region transfer)."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .plot_style import PALETTE, apply_pub_style, savefig_pub


def make_region_maps(out_dir=Path("reports/figures")):
    apply_pub_style()
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(11.5, 6.8), constrained_layout=True)
    configs = [
        ("ans", "Afanasy Nikitin Seamount (UTM 44S)"),
        ("ner", "Ninety East Ridge (UTM 45S)"),
    ]
    for r_idx, (reg, title) in enumerate(configs):
        d = np.load(f"data/processed/{reg}/feature_dataset.npz")
        oof = np.load(f"data/processed/{reg}/oof_scores.npz")["oof_late_fusion"]
        X, coords = d["X"], d["coords"]
        x_km, y_km = (coords[:, 0] - coords[:, 0].min()) / 1000.0, (coords[:, 1] - coords[:, 1].min()) / 1000.0

        panels = [
            (X[:, 0], "cividis", f"{title}\nBathymetry (m)"),
            (X[:, 3], "RdBu_r", f"{title}\nFree-Air Gravity (mGal)"),
            (np.clip(oof, 0, np.nanquantile(oof, 0.99)), "viridis", f"{title}\n5-Block OOF Late-Fusion Score"),
        ]
        for c_idx, (vals, cmap, ptitle) in enumerate(panels):
            ax = axes[r_idx, c_idx]
            ax.grid(False)
            sc = ax.scatter(x_km, y_km, c=vals, s=1.0, cmap=cmap, linewidths=0, rasterized=True)
            ax.set_title(ptitle)
            ax.set_xlabel("Easting (km)")
            ax.set_ylabel("Northing (km)")
            fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.03)

    savefig_pub(fig, out_dir / "fig1_ans_ner_maps.png")


def make_cv_comparison(out_dir=Path("reports/figures")):
    apply_pub_style()
    df = pd.read_csv("data/processed/spatial_cv_summary.csv")
    df = df[df["condition"] != "pca_linf_0.10"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), sharey=True, constrained_layout=True)
    conds = ["noise_0.20", "bathy_missing", "gravity_missing", "res_deg_4x"]
    labels = ["Noise\n($\\sigma=0.20$)", "Bathy\nMissing", "Gravity\nMissing", "Res. Deg.\n($4\\times$)"]
    x = np.arange(len(conds))
    w = 0.35

    for ax, reg, title in zip(axes, ["ANS", "NER"], ["Afanasy Nikitin Seamount (ANS)", "Ninety East Ridge (NER)"]):
        sub = df[df["region"] == reg].set_index("condition").loc[conds]
        ax.bar(x - w / 2, sub["comb_spearman_mean"], yerr=sub["comb_spearman_ci95"], width=w, label="Combined PCA", capsize=3.5, color=PALETTE["comb"])
        ax.bar(x + w / 2, sub["late_spearman_mean"], yerr=sub["late_spearman_ci95"], width=w, label="Late-Fusion PCA (Defense D)", capsize=3.5, color=PALETTE["late"])
        ax.axhline(0, color="#333333", linewidth=0.8, linestyle="--")
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(-0.6, 1.15)
        ax.set_title(title)
        ax.set_ylabel("Spearman $\\rho$ vs. Clean (5-Block CV $\\pm$ 95% CI)")
        ax.legend(frameon=False, loc="lower left")

    savefig_pub(fig, out_dir / "fig2_spatial_cv_robustness.png")


def make_transfer_plot(out_dir=Path("reports/figures")):
    apply_pub_style()
    df = pd.read_csv("data/processed/defense_comparison.csv")
    xfer = df[df["benchmark"].str.startswith("transfer_")].copy()
    fig, ax = plt.subplots(figsize=(6.8, 3.6), constrained_layout=True)
    x = np.arange(len(xfer))
    w = 0.32
    ax.bar(x - w / 2, xfer["combined_pca_spearman"], width=w, label="Combined PCA (Early Fusion)", color=PALETTE["comb"])
    ax.bar(x + w / 2, xfer["late_fusion_spearman"], width=w, label="Late-Fusion PCA (Defense D)", color=PALETTE["late"])
    ax.axhline(0, color="#333333", linewidth=0.8, linestyle="--")
    ax.set_xticks(x)
    ax.set_xticklabels(["ANS $\\rightarrow$ NER", "NER $\\rightarrow$ ANS"])
    ax.set_ylim(-0.2, 1.1)
    ax.set_ylabel("Spearman $\\rho$ vs. In-Region Target")
    ax.set_title("Cross-Region Spatial Transfer (ANS and NER)")
    ax.legend(frameon=False)
    savefig_pub(fig, out_dir / "fig3_cross_region_transfer.png")


def main():
    make_region_maps()
    make_cv_comparison()
    make_transfer_plot()
    print("Generated publication figures in reports/figures/")


if __name__ == "__main__":
    main()

