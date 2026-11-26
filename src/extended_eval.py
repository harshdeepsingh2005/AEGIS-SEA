"""Extended Set 2 & 3 Evaluation: MLP Autoencoder (Baseline C / E6), Ensemble Uncertainty, Defense C, and E14 Environmental Strata."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from .defenses import _fit_late_fusion, _score_late_fusion
from .models import MODALITIES, spatial_holdout
from .robustness import _rank_corr, _top_overlap


def _fit_ae(X_tr, hidden=(16, 3, 16), seed=42, noise_aug=0.0):
    sc = StandardScaler()
    Z_tr = sc.fit_transform(X_tr)
    if noise_aug > 0.0:
        rng = np.random.default_rng(seed)
        Z_fit = np.vstack([Z_tr, Z_tr + rng.normal(0, noise_aug, Z_tr.shape)])
    else:
        Z_fit = Z_tr
    ae = MLPRegressor(hidden_layer_sizes=hidden, max_iter=60, early_stopping=True, random_state=seed)
    ae.fit(Z_fit, Z_fit)
    return sc, ae


def _ae_err(sc, ae, X_te, z_override=None):
    Z = sc.transform(X_te) if z_override is None else z_override
    recon = ae.predict(Z)
    return np.mean((Z - recon) ** 2, axis=1)


def eval_ae_and_uncertainty(X_tr, X_te, region, seeds=(42, 43, 44)):
    """Evaluate Combined AE, Late-Fusion AE, Noise-Augmented AE (Defense C), and 3-seed ensemble uncertainty."""
    rows = []
    rng = np.random.default_rng(7)

    # 3-seed ensemble for Combined AE and Late-Fusion AE
    c_clean_list, lf_clean_list = [], []
    c_noise_list, lf_noise_list = [], []
    c_bdrop_list, lf_bdrop_list = [], []
    lf_aug_clean_list, lf_aug_noise_list = [], []

    sc0 = StandardScaler().fit(X_tr)
    Z_te_base = sc0.transform(X_te)
    noise_mat = rng.normal(0, 0.20, Z_te_base.shape)

    for s in seeds:
        # Combined AE
        c_sc, c_ae = _fit_ae(X_tr, hidden=(16, 3, 16), seed=s)
        Z_te = c_sc.transform(X_te)
        c_clean_list.append(_ae_err(c_sc, c_ae, None, z_override=Z_te))
        c_noise_list.append(_ae_err(c_sc, c_ae, None, z_override=Z_te + noise_mat))
        Z_bdrop = Z_te.copy(); Z_bdrop[:, MODALITIES["bathymetry"]] = 0.0
        c_bdrop_list.append(_ae_err(c_sc, c_ae, None, z_override=Z_bdrop))

        # Late-Fusion AE (clean & noise-augmented Defense C)
        for aug, cl_l, ns_l, bd_l in [
            (0.0, lf_clean_list, lf_noise_list, lf_bdrop_list),
            (0.20, lf_aug_clean_list, lf_aug_noise_list, None),
        ]:
            b_sc, b_ae = _fit_ae(X_tr[:, MODALITIES["bathymetry"]], hidden=(8, 2, 8), seed=s, noise_aug=aug)
            g_sc, g_ae = _fit_ae(X_tr[:, MODALITIES["gravity"]], hidden=(8, 1, 8), seed=s, noise_aug=aug)
            b_scale = float(np.mean(_ae_err(b_sc, b_ae, X_tr[:, MODALITIES["bathymetry"]])) + 1e-12)
            g_scale = float(np.mean(_ae_err(g_sc, g_ae, X_tr[:, MODALITIES["gravity"]])) + 1e-12)

            eb = _ae_err(b_sc, b_ae, X_te[:, MODALITIES["bathymetry"]]) / b_scale
            eg = _ae_err(g_sc, g_ae, X_te[:, MODALITIES["gravity"]]) / g_scale
            cl_l.append(0.5 * (eb + eg))

            eb_n = _ae_err(b_sc, b_ae, None, z_override=b_sc.transform(X_te[:, MODALITIES["bathymetry"]]) + noise_mat[:, MODALITIES["bathymetry"]]) / b_scale
            eg_n = _ae_err(g_sc, g_ae, None, z_override=g_sc.transform(X_te[:, MODALITIES["gravity"]]) + noise_mat[:, MODALITIES["gravity"]]) / g_scale
            ns_l.append(0.5 * (eb_n + eg_n))
            if bd_l is not None:
                bd_l.append(eg)

    def _agg(name, cond, clean_arrs, pert_arrs):
        c_mean = np.mean(clean_arrs, axis=0)
        p_mean = np.mean(pert_arrs, axis=0)
        c_std = float(np.mean(np.std(clean_arrs, axis=0)))
        rows.append({
            "region": region, "model": name, "condition": cond,
            "spearman_vs_clean": _rank_corr(c_mean, p_mean),
            "top_5pct_overlap": _top_overlap(c_mean, p_mean, 0.05),
            "mean_ensemble_std": round(c_std, 4),
        })

    _agg("Combined_AE", "noise_0.20", c_clean_list, c_noise_list)
    _agg("Combined_AE", "bathy_missing", c_clean_list, c_bdrop_list)
    _agg("Late_Fusion_AE", "noise_0.20", lf_clean_list, lf_noise_list)
    _agg("Late_Fusion_AE", "bathy_missing", lf_clean_list, lf_bdrop_list)
    _agg("Late_Fusion_AE_NoiseAug", "noise_0.20", lf_aug_clean_list, lf_aug_noise_list)
    return rows


def eval_environmental_strata(X_tr, X_te, region, seed=7):
    """E14: Evaluate noise & dropout stability across terrain-complexity (slope) and depth strata."""
    lf = _fit_late_fusion(X_tr)
    lf_clean = _score_late_fusion(lf, X_te)
    rng = np.random.default_rng(seed)
    Zb = lf[0][0].transform(X_te[:, MODALITIES["bathymetry"]]) + rng.normal(0, 0.20, (len(X_te), 3))
    Zg = lf[1][0].transform(X_te[:, MODALITIES["gravity"]]) + rng.normal(0, 0.20, (len(X_te), 2))
    lf_noise = 0.5 * (
        np.mean((Zb - lf[0][1].inverse_transform(lf[0][1].transform(Zb))) ** 2, axis=1) / lf[0][2]
        + np.mean((Zg - lf[1][1].inverse_transform(lf[1][1].transform(Zg))) ** 2, axis=1) / lf[1][2]
    )
    lf_bdrop = _score_late_fusion(lf, X_te, bathy_missing=True)

    slope = X_te[:, 1]
    depth = X_te[:, 0]
    s50, s85 = np.quantile(slope, [0.50, 0.85])
    d75 = np.quantile(depth, 0.75)

    strata = {
        "flat_abyssal_slope_lt50": slope < s50,
        "moderate_flank_slope_50_85": (slope >= s50) & (slope < s85),
        "steep_scarp_slope_top15": slope >= s85,
        "deep_basin_depth_lt75": depth < d75,
        "shallow_edifice_depth_top25": depth >= d75,
    }
    rows = []
    for sname, mask in strata.items():
        rows.append({
            "region": region, "stratum": sname, "n_cells": int(mask.sum()),
            "noise_0.20_spearman": _rank_corr(lf_clean[mask], lf_noise[mask]),
            "bathy_missing_spearman": _rank_corr(lf_clean[mask], lf_bdrop[mask]),
            "bathy_missing_top5": _top_overlap(lf_clean[mask], lf_bdrop[mask], 0.05),
        })
    return rows


def main():
    p = argparse.ArgumentParser(description="Extended Evaluation: AE, Uncertainty, Defense C, and E14 Strata")
    p.add_argument("--out-dir", default="data/processed")
    args = p.parse_args()
    out = Path(args.out_dir)

    ae_rows, strata_rows = [], []
    for reg in ("ans", "ner"):
        d = np.load(out / reg / "feature_dataset.npz")
        X, coords = d["X"], d["coords"]
        tr, te = spatial_holdout(coords)
        ae_rows.extend(eval_ae_and_uncertainty(X[tr], X[te], reg.upper()))
        strata_rows.extend(eval_environmental_strata(X[tr], X[te], reg.upper()))

    df_ae = pd.DataFrame(ae_rows)
    df_st = pd.DataFrame(strata_rows)
    df_ae.to_csv(out / "ae_and_uncertainty.csv", index=False)
    df_st.to_csv(out / "environmental_strata.csv", index=False)
    print("=== E6 Autoencoder & Defense C ===")
    print(df_ae.to_string(index=False))
    print("\n=== E14 Environmental Strata ===")
    print(df_st.to_string(index=False))


if __name__ == "__main__":
    main()

