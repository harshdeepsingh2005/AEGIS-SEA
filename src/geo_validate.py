"""Reproducible Gate 2 spatial matching of 5-block OOF top-1% peaks against data/references/geological_features.csv."""

from pathlib import Path
import numpy as np
import pandas as pd
from rasterio.warp import transform


def match_region(reg, crs, refs, top_n=5):
    d = np.load(f"data/processed/{reg}/feature_dataset.npz")
    oof = np.load(f"data/processed/{reg}/oof_scores.npz")
    X, coords = d["X"], d["coords"]
    reg_refs = refs[refs["region"] == reg.upper()]
    rows = []

    for det_name, key in [("OOF_CombinedPCA", "oof_combined"), ("OOF_LateFusion", "oof_late_fusion")]:
        s = oof[key]
        idx = np.argsort(-s)[:top_n]
        lons, lats = transform(crs, "EPSG:4326", coords[idx, 0], coords[idx, 1])
        for rank, (j, lon, lat) in enumerate(zip(idx, lons, lats), start=1):
            matched = reg_refs[
                (reg_refs["lon_min"] <= lon) & (lon <= reg_refs["lon_max"]) &
                (reg_refs["lat_min"] <= lat) & (lat <= reg_refs["lat_max"])
            ]
            fid = matched["feature_id"].iloc[0] if len(matched) else "UNMATCHED"
            fname = matched["feature_name"].iloc[0] if len(matched) else "Unmatched"
            rows.append({
                "region": reg.upper(),
                "detector": det_name,
                "rank": rank,
                "lon_deg": round(float(lon), 4),
                "lat_deg": round(float(lat), 4),
                "depth_m": round(float(X[j, 0]), 1),
                "gravity_mGal": round(float(X[j, 3]), 1),
                "score": round(float(s[j]), 3),
                "matched_feature_id": fid,
                "matched_feature_name": fname,
            })
    return rows


def main():
    refs = pd.read_csv("data/references/geological_features.csv")
    rows = match_region("ans", "EPSG:32744", refs) + match_region("ner", "EPSG:32745", refs)
    out = Path("data/processed/reference_matches.csv")
    df = pd.DataFrame(rows)
    df.to_csv(out, index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()

