"""Paper 2 Adversarial Robustness Benchmark: TM-1, TM-2 (spatially smooth bathymetry), TM-4 (adaptive Late Fusion), and matched controls."""

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter
from .defenses import _fit_late_fusion, _fit_pca, _pca_err, _score_late_fusion
from .geodata import _extract_feature_arrays, _read_reference, _align_to_reference
from .models import MODALITIES, spatial_holdout
from .robustness import _rank_corr, _top_overlap


def _suppression_rate(clean_score, pert_score, frac=0.05):
    """Fraction of clean top-5% cells that fall below the perturbed top-5% threshold."""
    k = max(1, int(np.ceil(len(clean_score) * frac)))
    ic = set(np.argpartition(clean_score, -k)[-k:])
    ip = set(np.argpartition(pert_score, -k)[-k:])
    return float(len(ic - ip) / k)


def _eval_tm1_and_tm4(X_tr, X_te, region, eps=0.10, seed=7):
    """TM-1 (Combined PCA) and TM-4 (Adaptive Late Fusion) + matched Rademacher random controls."""
    rng = np.random.default_rng(seed)
    c_sc, c_pca = _fit_pca(X_tr)
    Z_te = c_sc.transform(X_te)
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

    rand_dir = rng.choice([-1.0, 1.0], size=Z_te.shape)
    rows = []

    def _add(tm, model_name, cond, ref, pert):
        rows.append({
            "region": region, "threat_model": tm, "model": model_name, "condition": cond,
            "n_test": len(ref),
            "spearman_vs_clean": _rank_corr(ref, pert),
            "top_5pct_overlap": _top_overlap(ref, pert, 0.05),
            "top_5pct_suppression_rate": _suppression_rate(ref, pert, 0.05),
        })

    # TM-1: Combined PCA inflation, suppression, and matched random control
    _add("TM-1", "Combined_PCA", f"random_linf_{eps}", c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te + eps * rand_dir))
    _add("TM-1", "Combined_PCA", f"inflate_linf_{eps}", c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te + eps * c_dir))
    _add("TM-1", "Combined_PCA", f"suppress_linf_{eps}", c_clean, _pca_err(c_sc, c_pca, None, z_override=Z_te - eps * c_dir))

    # TM-4: Adaptive Late Fusion suppression & matched random control
    lf_rand = 0.5 * (
        _pca_err(lf[0][0], lf[0][1], None, z_override=Zb + eps * rand_dir[:, MODALITIES["bathymetry"]]) / lf[0][2]
        + _pca_err(lf[1][0], lf[1][1], None, z_override=Zg + eps * rand_dir[:, MODALITIES["gravity"]]) / lf[1][2]
    )
    lf_supp = 0.5 * (
        _pca_err(lf[0][0], lf[0][1], None, z_override=Zb - eps * db) / lf[0][2]
        + _pca_err(lf[1][0], lf[1][1], None, z_override=Zg - eps * dg) / lf[1][2]
    )
    _add("TM-4", "Late_Fusion", f"random_linf_{eps}", lf_clean, lf_rand)
    _add("TM-4", "Late_Fusion", f"adaptive_suppress_linf_{eps}", lf_clean, lf_supp)

    # TM-5: Transfer attack (PCA residual perturbation evaluated against Isolation Forest)
    from sklearn.ensemble import IsolationForest
    iso = IsolationForest(n_estimators=200, contamination="auto", random_state=42, n_jobs=-1).fit(Z_te[:1] if len(Z_te) == 0 else c_sc.transform(X_tr))
    iso_clean = -iso.score_samples(Z_te)
    iso_xfer_supp = -iso.score_samples(Z_te - eps * c_dir)
    _add("TM-5", "IsolationForest", f"pca_transfer_suppress_{eps}", iso_clean, iso_xfer_supp)
    return rows


def _eval_tm2_smooth_bathy(bathy_path, grav_path, X_tr, X_te, test_rc, region, max_m=50.0, sigma_px=2.0, seed=7):
    """TM-2: Spatially smooth bathymetry perturbation (<=50 m) with recomputed slope & roughness vs matched smooth random control."""
    bathy, bvalid, _, transform, crs = _read_reference(bathy_path)
    gravity, _ = _align_to_reference(grav_path, transform, crs, bathy.shape)
    dx, dy = abs(float(transform.a)), abs(float(transform.e))

    rng = np.random.default_rng(seed)
    raw_noise = gaussian_filter(rng.normal(0, 1.0, bathy.shape).astype("float32"), sigma=sigma_px)
    smooth_rand = max_m * raw_noise / (np.max(np.abs(raw_noise)) + 1e-12)

    # Targeted smooth depth bias: flatten high-relief areas toward local smoothed bathymetry (clipped to +-50 m)
    b_smooth = gaussian_filter(np.where(bvalid, bathy, np.nanmedian(bathy[bvalid])), sigma=sigma_px)
    targeted_delta = np.clip(b_smooth - bathy, -max_m, max_m)

    c_sc, c_pca = _fit_pca(X_tr)
    lf = _fit_late_fusion(X_tr)
    c_clean = _pca_err(c_sc, c_pca, X_te)
    lf_clean = _score_late_fusion(lf, X_te)

    rows = []
    r_idx, c_idx = test_rc[:, 0], test_rc[:, 1]
    for label, delta in [(f"smooth_random_{int(max_m)}m", smooth_rand), (f"smooth_relief_flatten_{int(max_m)}m", targeted_delta)]:
        b_pert = np.where(bvalid, bathy + delta, np.nan).astype("float32")
        arrays = _extract_feature_arrays(b_pert, gravity, dy, dx)
        X_pert = np.column_stack([a[r_idx, c_idx] for a in arrays]).astype("float32")
        fin = np.isfinite(X_pert).all(axis=1)
        c_p = _pca_err(c_sc, c_pca, X_pert[fin])
        lf_p = _score_late_fusion(lf, X_pert[fin])
        for mname, ref, p in [("Combined_PCA", c_clean[fin], c_p), ("Late_Fusion", lf_clean[fin], lf_p)]:
            rows.append({
                "region": region, "threat_model": "TM-2", "model": mname, "condition": label,
                "n_test": int(fin.sum()),
                "spearman_vs_clean": _rank_corr(ref, p),
                "top_5pct_overlap": _top_overlap(ref, p, 0.05),
                "top_5pct_suppression_rate": _suppression_rate(ref, p, 0.05),
            })
    return rows


def main():
    p = argparse.ArgumentParser(description="Paper 2 Adversarial Benchmark")
    p.add_argument("--out-dir", default="experiments/paper_02_adversarial")
    args = p.parse_args()
    out = Path(args.out_dir)
    (out / "results").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)

    rows = []
    for reg in ("ans", "ner"):
        d = np.load(f"data/processed/{reg}/feature_dataset.npz")
        X, coords, rc = d["X"], d["coords"], d["rc"]
        tr, te = spatial_holdout(coords)
        rows.extend(_eval_tm1_and_tm4(X[tr], X[te], reg.upper(), eps=0.10))
        rows.extend(_eval_tm2_smooth_bathy(f"data/raw/{reg}/bathymetry.tif", f"data/raw/{reg}/gravity.tif", X[tr], X[te], rc[te], reg.upper()))

    df = pd.DataFrame(rows)
    df.to_csv(out / "results/adversarial_benchmark.csv", index=False)
    print(df.to_string(index=False))

    # Plot summary figure
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5), sharey=True, constrained_layout=True)
    for ax, reg in zip(axes, ["ANS", "NER"]):
        sub = df[df["region"] == reg]
        labels = [f"{r.threat_model}\n{r.condition}" for _, r in sub.iterrows()]
        colors = ["#1b9e77" if "Late_Fusion" in m else "#d95f02" for m in sub["model"]]
        ax.barh(np.arange(len(sub)), sub["top_5pct_suppression_rate"], color=colors)
        ax.set_yticks(np.arange(len(sub)))
        ax.set_yticklabels(labels, fontsize=8)
        ax.set_xlabel("Top-5% Anomaly Suppression Rate")
        ax.set_title(f"{reg} — Attack vs. Matched Control")
        ax.invert_yaxis()
    fig.savefig(out / "figures/fig_p2_adversarial.png", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    main()

