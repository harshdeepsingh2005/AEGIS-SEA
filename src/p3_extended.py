"""Paper 3 Extended Analysis: 6x6 Indian Ocean cross-region transfer matrix & 6-region bathymetry/gravity maps."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .defenses import _fit_late_fusion, _fit_pca, _pca_err, _score_late_fusion
from .models import spatial_holdout
from .robustness import _rank_corr

REGIONS = ["ANS", "NER", "CARL", "CHAG", "BROK", "RTJ"]


def main():
    out = Path("experiments/paper_03_geological")
    (out / "results").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)

    datasets = {}
    for r in REGIONS:
        d = np.load(f"data/processed/{r.lower()}/feature_dataset.npz")
        datasets[r] = (d["X"], d["coords"])

    comb_mat = np.zeros((6, 6))
    late_mat = np.zeros((6, 6))
    rows = []

    for i, src in enumerate(REGIONS):
        X_src, _ = datasets[src]
        c_xf_sc, c_xf_pca = _fit_pca(X_src)
        lf_xf = _fit_late_fusion(X_src)
        for j, tgt in enumerate(REGIONS):
            X_tgt, coords_tgt = datasets[tgt]
            tr, te = spatial_holdout(coords_tgt)
            X_te = X_tgt[te]
            c_in_sc, c_in_pca = _fit_pca(X_tgt[tr])
            lf_in = _fit_late_fusion(X_tgt[tr])

            c_ref = _pca_err(c_in_sc, c_in_pca, X_te)
            lf_ref = _score_late_fusion(lf_in, X_te)
            c_pred = _pca_err(c_xf_sc, c_xf_pca, X_te)
            lf_pred = _score_late_fusion(lf_xf, X_te)

            rc_val = _rank_corr(c_ref, c_pred)
            rl_val = _rank_corr(lf_ref, lf_pred)
            comb_mat[i, j] = rc_val
            late_mat[i, j] = rl_val
            rows.append({"train_region": src, "test_region": tgt, "combined_pca_spearman": rc_val, "late_fusion_spearman": rl_val})

    pd.DataFrame(rows).to_csv(out / "results/transfer_6x6.csv", index=False)

    from .plot_style import apply_pub_style, savefig_pub
    apply_pub_style()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), constrained_layout=True)
    for ax, mat, title in zip(axes, [comb_mat, late_mat], ["Combined PCA (Early Fusion)", "Late-Fusion PCA (Defense D)"]):
        ax.grid(False)
        im = ax.imshow(mat, vmin=-0.5, vmax=1.0, cmap="RdYlGn")
        ax.set_xticks(range(6)); ax.set_xticklabels(REGIONS)
        ax.set_yticks(range(6)); ax.set_yticklabels(REGIONS)
        ax.set_xlabel("Target Region (Test)"); ax.set_ylabel("Source Region (Train)")
        ax.set_title(title)
        for i in range(6):
            for j in range(6):
                ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center", fontsize=7.5, color="black")
    fig.colorbar(im, ax=axes, label="Spearman $\\rho$ vs. In-Region Target", fraction=0.025, pad=0.02)
    savefig_pub(fig, out / "figures/fig_p3_6x6_transfer.png")
    print("Saved 6x6 transfer matrix and fig_p3_6x6_transfer.png.")


if __name__ == "__main__":
    main()

