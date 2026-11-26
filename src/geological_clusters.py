"""Paper 3 Geological Characterisation: connected-component anomaly extraction, threshold sensitivity, and modality support."""

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rasterio.warp import transform
from scipy.ndimage import label


def _extract_clusters(reg, crs, refs, frac=0.01, min_cells=10):
    d = np.load(f"data/processed/{reg}/feature_dataset.npz")
    oof = np.load(f"data/processed/{reg}/oof_scores.npz")
    X, coords, rc = d["X"], d["coords"], d["rc"]
    s = oof["oof_late_fusion"]

    # Grid dimensions from rc
    H, W = int(rc[:, 0].max()) + 1, int(rc[:, 1].max()) + 1
    idx_grid = np.full((H, W), -1, dtype="int32")
    idx_grid[rc[:, 0], rc[:, 1]] = np.arange(len(X), dtype="int32")

    thresh = np.nanquantile(s, 1.0 - frac)
    mask = np.zeros((H, W), dtype=bool)
    sel = s >= thresh
    mask[rc[sel, 0], rc[sel, 1]] = True

    labeled, n_comp = label(mask, structure=np.ones((3, 3), dtype=int))
    b_p95 = np.quantile(np.abs(X[:, 0] - np.median(X[:, 0])), 0.95)
    g_p95 = np.quantile(np.abs(X[:, 3] - np.median(X[:, 3])), 0.95)
    b_med, g_med = float(np.median(X[:, 0])), float(np.median(X[:, 3]))
    reg_refs = refs[refs["region"] == reg.upper()]

    clusters = []
    isolated_cells = 0
    for cid in range(1, n_comp + 1):
        rr, cc = np.where(labeled == cid)
        if len(rr) < min_cells:
            isolated_cells += len(rr)
            continue
        pts = idx_grid[rr, cc]
        pts = pts[pts >= 0]
        lons, lats = transform(crs, "EPSG:4326", coords[pts, 0], coords[pts, 1])
        clon, clat = float(np.mean(lons)), float(np.mean(lats))
        matched = reg_refs[
            (reg_refs["lon_min"] <= clon) & (clon <= reg_refs["lon_max"]) &
            (reg_refs["lat_min"] <= clat) & (clat <= reg_refs["lat_max"])
        ]
        fid = matched["feature_id"].iloc[0] if len(matched) else "UNMATCHED"

        b_anom = bool(np.mean(np.abs(X[pts, 0] - b_med) >= b_p95) > 0.1)
        g_anom = bool(np.mean(np.abs(X[pts, 3] - g_med) >= g_p95) > 0.1)
        support = "both" if (b_anom and g_anom) else ("bathymetry_only" if b_anom else ("gravity_only" if g_anom else "derivative_driven"))

        clusters.append({
            "region": reg.upper(),
            "cluster_id": f"{reg.upper()}-C{len(clusters)+1:02d}",
            "n_cells": int(len(pts)),
            "approx_area_km2": round(float(len(pts) * 0.21), 2),
            "centroid_lon": round(clon, 4),
            "centroid_lat": round(clat, 4),
            "depth_min_m": round(float(X[pts, 0].min()), 1),
            "depth_max_m": round(float(X[pts, 0].max()), 1),
            "relief_m": round(float(X[pts, 0].max() - X[pts, 0].min()), 1),
            "mean_slope": round(float(X[pts, 1].mean()), 4),
            "mean_gravity_mGal": round(float(X[pts, 3].mean()), 2),
            "mean_oof_score": round(float(s[pts].mean()), 2),
            "modality_support": support,
            "matched_ref_id": fid,
        })

    sens = {
        "region": reg.upper(),
        "top_fraction": frac,
        "total_selected_cells": int(sel.sum()),
        "total_components": int(n_comp),
        "coherent_clusters_ge10": len(clusters),
        "coherent_cells": int(sum(c["n_cells"] for c in clusters)),
        "isolated_cells_lt10": int(isolated_cells),
    }
    return clusters, sens, coords, s, sel


def main():
    p = argparse.ArgumentParser(description="Paper 3 Anomaly-Region Extraction")
    p.add_argument("--out-dir", default="experiments/paper_03_geological")
    args = p.parse_args()
    out = Path(args.out_dir)
    (out / "results").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)

    refs = pd.read_csv("data/references/geological_features.csv")
    sens_rows, cluster_rows = [], []

    from .plot_style import PALETTE, apply_pub_style, savefig_pub
    apply_pub_style()
    fig, axes = plt.subplots(2, 3, figsize=(11.5, 6.8), constrained_layout=True)
    reg_specs = [
        ("ans", "EPSG:32744", "ANS (UTM 44S)"),
        ("ner", "EPSG:32745", "NER (UTM 45S)"),
        ("carl", "EPSG:32641", "CARL (UTM 41N)"),
        ("chag", "EPSG:32743", "CHAG (UTM 43S)"),
        ("brok", "EPSG:32746", "BROK (UTM 46S)"),
        ("rtj", "EPSG:32742", "RTJ (UTM 42S)"),
    ]
    for ax, (reg, crs, title) in zip(axes.ravel(), reg_specs):
        # Use oof_late_fusion if available, else fall back to combined PCA test/full scores from run_pipeline
        oof_path = Path(f"data/processed/{reg}/oof_scores.npz")
        if not oof_path.exists():
            # Compute 5-block OOF Late-Fusion scores on the fly
            from .spatial_cv import assign_spatial_blocks
            from .defenses import _fit_late_fusion, _score_late_fusion
            d = np.load(f"data/processed/{reg}/feature_dataset.npz")
            X_r, coords_r = d["X"], d["coords"]
            blocks = assign_spatial_blocks(coords_r, n_blocks=5)
            oof_l = np.full(len(X_r), np.nan, dtype="float64")
            for b in range(5):
                te = blocks == b
                oof_l[te] = _score_late_fusion(_fit_late_fusion(X_r[~te]), X_r[te])
            np.savez_compressed(oof_path, oof_late_fusion=oof_l)
        for frac in (0.01, 0.02, 0.05):
            clusters, sens, coords, s, sel = _extract_clusters(reg, crs, refs, frac=frac, min_cells=10)
            sens_rows.append(sens)
            if frac == 0.01:
                cluster_rows.extend(clusters)
                x_km = (coords[:, 0] - coords[:, 0].min()) / 1000.0
                y_km = (coords[:, 1] - coords[:, 1].min()) / 1000.0
                ax.grid(False)
                ax.scatter(x_km[~sel], y_km[~sel], c="#E0E0E0", s=0.6, rasterized=True)
                ax.scatter(x_km[sel], y_km[sel], c=PALETTE["comb"], s=2.2, rasterized=True, label="Top-1% OOF")
                ax.set_title(f"{title}\n({len(clusters)} clusters $\\geq 10$ cells)")
                ax.set_xlabel("Easting (km)")
                ax.set_ylabel("Northing (km)")
                ax.legend(frameon=False, loc="upper right", fontsize=7.5)

    pd.DataFrame(sens_rows).to_csv(out / "results/threshold_sensitivity.csv", index=False)
    df_c = pd.DataFrame(cluster_rows)
    df_c.to_csv(out / "results/anomaly_clusters.csv", index=False)
    savefig_pub(fig, out / "figures/fig_p3_clusters.png")

    print("=== Threshold Sensitivity ===")
    print(pd.DataFrame(sens_rows).to_string(index=False))
    print("\n=== Top-1% Coherent Clusters ===")
    print(df_c.to_string(index=False))


if __name__ == "__main__":
    main()

