"""Deterministic unit tests for core AEGIS-SEA scientific primitives."""

import numpy as np
from src.defenses import _fit_late_fusion, _score_late_fusion
from src.geodata import _grad_magnitude, _smooth_raster_nan_aware
from src.models import spatial_holdout
from src.spatial_cv import assign_spatial_blocks


def test_nan_aware_smoothing_preserves_mask():
    arr = np.ones((8, 8), dtype="float32") * 100.0
    arr[0, :] = np.nan
    valid = np.isfinite(arr)
    out = _smooth_raster_nan_aware(arr, valid, sigma_px=1.0)
    assert np.all(np.isnan(out[0, :])), "NaN mask must be preserved after smoothing"
    assert np.allclose(out[1:, :], 100.0, atol=1e-4), "Constant field should remain unbiased"


def test_gradient_propagates_nan_without_cliff():
    arr = np.ones((6, 6), dtype="float32") * 50.0
    arr[0, 0] = np.nan
    g = _grad_magnitude(arr, 100.0, 100.0)
    assert np.isnan(g[0, 0])
    assert np.isclose(g[3, 3], 0.0)


def test_spatial_holdout_and_blocks():
    coords = np.column_stack([np.linspace(0, 1000, 200), np.zeros(200)])
    train, test = spatial_holdout(coords, test_fraction=0.20)
    assert train.sum() == 160 and test.sum() == 40
    assert coords[train, 0].max() < coords[test, 0].min()
    blocks = assign_spatial_blocks(coords, n_blocks=5)
    assert set(blocks) == {0, 1, 2, 3, 4}


def test_late_fusion_handles_missing_branch():
    rng = np.random.default_rng(0)
    X_tr = rng.normal(0, 1, (200, 5)).astype("float32")
    X_te = rng.normal(0, 1, (40, 5)).astype("float32")
    lf = _fit_late_fusion(X_tr)
    s_both = _score_late_fusion(lf, X_te)
    s_bathy = _score_late_fusion(lf, X_te, grav_missing=True)
    s_grav = _score_late_fusion(lf, X_te, bathy_missing=True)
    assert np.all(np.isfinite(s_both)) and np.all(np.isfinite(s_bathy)) and np.all(np.isfinite(s_grav))
    assert np.allclose(s_both, 0.5 * (s_bathy + s_grav), atol=1e-6)


if __name__ == "__main__":
    test_nan_aware_smoothing_preserves_mask()
    test_gradient_propagates_nan_without_cliff()
    test_spatial_holdout_and_blocks()
    test_late_fusion_handles_missing_branch()
    print("All unit tests PASSED.")

