# Paper 2 — Formal Adversarial Threat Models

All attacks are evaluated on held-out spatial blocks only, with matched clean and non-targeted controls at identical perturbation budgets.

| Field | TM-1 (Feature-Space $L_\infty$) | TM-2 (Spatially Smooth Bathymetry) | TM-4 (Adaptive Late-Fusion) |
|---|---|---|---|
| **Attacker knowledge** | White-box (scaler + Combined PCA) | White-box / physical proxy (bathymetry raster + derivatives) | White-box (both decoupled PCA encoders + normalization scales) |
| **Accessible inputs** | All 5 standardized features | Bathymetry raster $B$ only (gravity unchanged) | Both bathymetry and gravity standardized features |
| **Spatial support** | Held-out test cells | Full held-out raster (Gaussian-smoothed $\sigma=2.0\text{ px}$) | Held-out test cells |
| **Perturbation budget** | $L_\infty \le \varepsilon \in \{0.05, 0.10\}$ (std. units) | $\|\Delta B\|_\infty \le 50\text{ m}$ (bathymetry) | $L_\infty \le \varepsilon \in \{0.05, 0.10\}$ per branch |
| **Smoothness constraint** | None (feature-space upper bound) | Gaussian kernel $\sigma = 2.0\text{ px}$ ($\sim 920\text{ m}$) | None (adaptive worst-case upper bound) |
| **Validity mask** | Applied to valid interior cells only | Preserves `NaN` mask; recomputes slope & roughness | Applied to valid interior cells only |
| **Objective** | Score inflation ($+r$) or rank suppression ($-r$) | Rank suppression on top anomalies | Rank suppression ($-r_m$) across both decoupled branches |
| **Success criterion** | Top-5% overlap drop & suppression rate vs. matched random control | Top-5% overlap drop vs. matched smooth random control | Adaptive degradation of Late Fusion vs. undefended Combined PCA |

