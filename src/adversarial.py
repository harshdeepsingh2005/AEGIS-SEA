"""Paper 2 Extended Adversarial Benchmark: multi-budget TM-1, TM-2, TM-4, TM-5, and matched controls."""

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter
from sklearn.ensemble import IsolationForest
from .defenses import _fit_late_fusion, _fit_pca, _pca_err, _score_late_fusion
from .geodata import _align_to_reference, _extract_feature_arrays, _read_reference
from .models import MODALITIES, spatial_holdout
from .robustness import _rank_corr, _top_overlap


def _suppression_rate(clean_score, pert_score, frac=0.05):
    k = max(1, int(np.ceil(len(clean_score) * frac)))
    ic = set(np.argpartition(clean_score, -k)[-k:])
    ip = set(np.argpartition(pert_score, -k)[-k:])
    return float(len(ic - ip) / k)


def _eval_feature_attacks(X_tr, X_te, region, eps_list=(0.02, 0.05, 0.10, 0.20), seed=7):
    rng = np.random.default_rng(seed)
    c_sc, c_pca = _fit_pca(X_tr)
    Z_tr, Z_te = c_sc.transform(X_tr), c_sc.transform(X_te)
    c_clean = _pca_err(c_sc, c_pca, None, z_override=Z_te)
    c_res = Z_te - c_pca.inverse_transform(c_pca.transform(Z_te))
    c_dir = c_res / (np.max(np.abs(c_res), axis=1, keepdims=True) + 1e-12)

    lf = _fit_late_fusion(X_tr)
    lf_clean = _score_late_fusion(lf, X_te)
    Zb = lf[0][0].transform(X_te[:, MODALITIES["bathymetry"]])
    Zg = lf[1][0].transform(X_te[:, MODALITIES["gravity"]])
    rb = Zb - lf[0][1].inverse_transform(lf[0][1].transform(Zb))
    rg = Zg - lf[1][1].inverse_transform(lf[1][1].transform(Zg))
    db = rb / (np.max(np.abs(rb), axis=1, keepdims=True) + 1e-12)
    dg = rg / (np.max(np.abs(rg), axis=1, keepdims=True) + 1e-12)

    iso = IsolationForest(n_estimators=200, contamination="auto", random_state=42, n_jobs=-1).fit(Z_tr)
    iso_clean = -iso.score_samples(Z_te)
    rand_dir = rng.choice([-1.0, 1.0], size=Z_te.shape)

    rows = []
    def _add(tm, mname, cond, budget, ref, pert):
        rows.append({
            "region": region, "threat_model": tm, "model": mname, "condition": cond, "budget": budget,
            "n_test": len(ref), "spearman_vs_clean": _rank_corr(ref, pert),
            "top_5pct_overlap": _top_overlap(ref, pert, 0.05),
            "top_5pct_suppression_rate": _suppression_rate(ref, pert, 0.05),
        })

    for eps in eps_list:
        _add("TM-1", "Combined_PCA", f"random_linf_{eps}", eps, c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te + eps * rand_dir))
        _add("TM-1", "Combined_PCA", f"inflate_linf_{eps}", eps, c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te + eps * c_dir))
        _add("TM-1", "Combined_PCA", f"suppress_linf_{eps}", eps, c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te - eps * c_dir))

        lf_rand = 0.5 * (
            _pca_err(lf[0][0], lf[0][1], None, z_override=Zb + eps * rand_dir[:, MODALITIES["bathymetry"]]) / lf[0][2]
            + _pca_err(lf[1][0], lf[1][1], None, z_override=Zg + eps * rand_dir[:, MODALITIES["gravity"]]) / lf[1][2]
        )
        lf_supp = 0.5 * (
            _pca_err(lf[0][0], lf[0][1], None, z_override=Zb - eps * db) / lf[0][2]
            + _pca_err(lf[1][0], lf[1][1], None, z_override=Zg - eps * dg) / lf[1][2]
        )
        _add("TM-4", "Late_Fusion", f"random_linf_{eps}", eps, lf_clean, lf_rand)
        _add("TM-4", "Late_Fusion", f"adaptive_suppress_linf_{eps}", eps, lf_clean, lf_supp)
        _add("TM-5", "IsolationForest", f"pca_transfer_suppress_{eps}", eps, iso_clean, -iso.score_samples(Z_te - eps * c_dir))
    return rows


def _eval_tm2_sweep(bathy_path, grav_path, X_tr, X_te, test_rc, region, budgets_m=(10.0, 25.0, 50.0, 100.0), sigma_px=2.0, seed=7):
    bathy, bvalid, _, transform, crs = _read_reference(bathy_path)
    gravity, _ = _align_to_reference(grav_path, transform, crs, bathy.shape)
    dx, dy = abs(float(transform.a)), abs(float(transform.e))
    rng = np.random.default_rng(seed)
    raw_noise = gaussian_filter(rng.normal(0, 1.0, bathy.shape).astype("float32"), sigma=sigma_px)
    unit_rand = raw_noise / (np.max(np.abs(raw_noise)) + 1e-12)
    b_smooth = gaussian_filter(np.where(bvalid, bathy, np.nanmedian(bathy[bvalid])), sigma=sigma_px)

    c_sc, c_pca = _fit_pca(X_tr)
    lf = _fit_late_fusion(X_tr)
    c_clean, lf_clean = _pca_err(c_sc, c_pca, X_te), _score_late_fusion(lf, X_te)

    rows = []
    r_idx, c_idx = test_rc[:, 0], test_rc[:, 1]
    for max_m in budgets_m:
        for label, delta in [(f"smooth_random_{int(max_m)}m", max_m * unit_rand), (f"smooth_relief_flatten_{int(max_m)}m", np.clip(b_smooth - bathy, -max_m, max_m))]:
            b_pert = np.where(bvalid, bathy + delta, np.nan).astype("float32")
            arrays = _extract_feature_arrays(b_pert, gravity, dy, dx)
            X_pert = np.column_stack([a[r_idx, c_idx] for a in arrays]).astype("float32")
            fin = np.isfinite(X_pert).all(axis=1)
            for mname, ref, p in [("Combined_PCA", c_clean[fin], _pca_err(c_sc, c_pca, X_pert[fin])), ("Late_Fusion", lf_clean[fin], _score_late_fusion(lf, X_pert[fin]))]:
                rows.append({
                    "region": region, "threat_model": "TM-2", "model": mname, "condition": label, "budget": max_m,
                    "n_test": int(fin.sum()), "spearman_vs_clean": _rank_corr(ref, p),
                    "top_5pct_overlap": _top_overlap(ref, p, 0.05),
                    "top_5pct_suppression_rate": _suppression_rate(ref, p, 0.05),
                })
    return rows


def main():
    out = Path("experiments/paper_02_adversarial")
    (out / "results").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)

    rows = []
    for reg in ("ans", "ner"):
        d = np.load(f"data/processed/{reg}/feature_dataset.npz")
        X, coords, rc = d["X"], d["coords"], d["rc"]
        tr, te = spatial_holdout(coords)
        rows.extend(_eval_feature_attacks(X[tr], X[te], reg.upper()))
        rows.extend(_eval_tm2_sweep(f"data/raw/{reg}/bathymetry.tif", f"data/raw/{reg}/gravity.tif", X[tr], X[te], rc[te], reg.upper()))

    df = pd.DataFrame(rows)
    df.to_csv(out / "results/adversarial_benchmark.csv", index=False)

    from .plot_style import PALETTE, apply_pub_style, savefig_pub
    apply_pub_style()

    # Budget-curve figure
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.8), sharey=True, constrained_layout=True)
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = df[(df["region"] == reg) & (df["threat_model"].isin(["TM-1", "TM-4", "TM-5"]))]
        for cond, lbl, m, col in [
            ("suppress_linf_", "TM-1 Combined PCA Suppress", "o", PALETTE["comb"]),
            ("adaptive_suppress_linf_", "TM-4 Late Fusion Adaptive", "s", PALETTE["late"]),
            ("random_linf_", "TM-4 Late Fusion Random", "^", PALETTE["neutral"]),
            ("pca_transfer_suppress_", "TM-5 IsoForest Transfer", "D", PALETTE["iso"]),
        ]:
            s2 = sub[sub["condition"].str.startswith(cond)]
            if cond == "random_linf_":
                s2 = s2[s2["model"] == "Late_Fusion"]
            ax.plot(s2["budget"], s2["top_5pct_suppression_rate"], marker=m, color=col, linewidth=1.6, label=lbl)
        ax.set_xlabel("Perturbation Budget ($L_\\infty$ std. units)")
        ax.set_ylabel("Top-5% Anomaly Suppression Rate")
        ax.set_title(f"{reg}: Multi-Budget Attack Curves")
        ax.legend(frameon=False, fontsize=7.5)
    savefig_pub(fig, out / "figures/fig_p2_budget_curves.png")
    print(f"Saved {len(df)} Paper 2 benchmark rows and budget curves.")


if __name__ == "__main__":
    main()
