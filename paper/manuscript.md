# Reliability of Multimodal Geophysical Anomaly Detection Under Spatial Resolution Mismatch and Sensor Degradation: Case Studies in the Indian Ocean

**Authors:** Harshdeep Singh, Aditya Vardhan Singh, Vaibhav Mohanty, Shubhaayu Madaan, Poorv Patidar  
**Affiliation:** Lovely Professional University, Phagwara, Punjab, India  
**Target Venue:** IEEE International Geoscience and Remote Sensing Symposium (IGARSS)

## Abstract

Multimodal machine learning detectors applied to marine geophysical grids are vulnerable to spatial resolution mismatch, missing observations, and distribution shift across distinct seafloor settings. Using two contrasting Indian Ocean volcanic structures, **Afanasy Nikitin Seamount (ANS)** in the Central Indian Basin (`EPSG:32744`) and a segment of the **Ninety East Ridge (NER)** (`EPSG:32745`), we evaluate Isolation Forest and Principal Component Analysis (PCA) reconstruction detectors trained on `SRTM15+` bathymetry (`462.09 m` on ANS; `458.96 m` on NER) and Scripps 1-arc-minute free-air marine gravity (`1847.00 m` on ANS; `1821.68 m` on NER, roughly 4 times coarser). Across 5-block longitudinal spatial cross-validation ($N = 150{,}000$ sampled interior cells per region), early feature concatenation (`Combined PCA`) suffers severe ranking collapse under missing modalities (ANS gravity missing: Spearman $\rho = -0.085 \pm 0.570$; NER bathymetry missing: $\rho = -0.023 \pm 0.300$) and asymmetric cross-region transfer failure (`ANS -> NER`: $\rho = -0.134$, top-5% overlap `0.470`). Replacing early concatenation with **Late-Fusion Per-Modality Score Aggregation** restores `ANS -> NER` transfer ($\rho = 0.936$, top-5% overlap `0.957`) and stabilizes missing-modality rankings (`ANS` bathymetry missing: $\rho = 0.904 \pm 0.046$; `NER` bathymetry missing: $\rho = 0.938 \pm 0.082$). Under isotropic feature noise ($\sigma = 0.20$), however, Late Fusion degrades more than Combined PCA ($\rho = 0.108 \pm 0.093$ vs. $0.729 \pm 0.131$ on ANS), exposing an accuracy-noise trade-off. Out-of-fold anomaly peaks align with documented summit and guyot scarps on ANS and ridge-crest scarps on NER, though without pixel-level ground-truth labels, scores represent statistical unusualness rather than confirmed geological discoveries.

**Index Terms:** Geophysical anomaly detection, multimodal learning, bathymetry, gravity, Indian Ocean, spatial cross-validation, sensor degradation, robustness.

## I. Introduction

Geophysical interpretation of submarine volcanic systems increasingly relies on observations acquired by different instruments at different spatial and temporal scales. Bathymetric and gravity observations provide complementary structural information, yet their native resolution (`0.004167°` vs. `~0.0167°`), uncertainty, and spatial coverage differ by roughly a factor of four.

Machine-learning anomaly detection offers a quantitative way to rank statistically unusual spatial patterns. However, an anomaly score is not itself proof of a geological feature, and its reliability depends on how modalities are aligned, how spatial holdouts are constructed, and how detectors behave under missing or degraded inputs.

This study investigates these reliability questions across two contrasting Indian Ocean volcanic regions: **Afanasy Nikitin Seamount (ANS)** and the **Ninety East Ridge (NER)**. Specifically, we address four questions:
1. How sensitive are multimodal anomaly rankings to raster-space resolution degradation (`2x`, `4x`) and missing modalities?
2. Do multimodal anomaly models transfer across distinct Indian Ocean seafloor structures (`ANS <-> NER`)?
3. Can late-fusion per-modality score aggregation stabilize rankings under modality dropout and cross-region shift?
4. How do out-of-fold anomaly peaks compare against published Indian Ocean geological references?

## II. Related Work

### A. Seafloor and Seamount Mapping
Global seamount inventories have been constructed from satellite-altimetry-derived gravity anomalies \cite{kim2011seamounts} and 30-arc-second bathymetry \cite{yesson2011seamounts}, alongside global 15-arc-second bathymetric synthesis (`SRTM15+`) \cite{tozer2019srtm15plus} and marine gravity models \cite{sandwell2014gravity}. For our Indian Ocean case studies, Krishna et al. \cite{krishna2014ans} and Paul et al. \cite{paul1990ans} document the plateau and guyot morphology and gravity-bathymetry transfer characteristics of ANS. For NER, Sreejith and Krishna \cite{sreejith2013ner} analyze isostatic compensation and structural segmentation along the ridge.

### B. Multimodal Geophysical Learning and Robustness
Standard multimodal workflows often concatenate interpolated rasters into a single feature vector (early fusion). Early fusion entangles cross-modality covariance, creating fragility when one modality is missing, smoothed, or shifted in a new geological domain. Random cell-level splitting also leaks spatially autocorrelated neighbors across train and test sets, so spatial block cross-validation is required.

## III. Study Area and Data

### A. Study Areas
1. **Afanasy Nikitin Seamount (ANS, Primary):** `81.5°E–84.5°E, 4.5°S–1.5°S`, projected to `EPSG:32744` (WGS 84 / UTM Zone 44S). Depth spans `-5300.86 m` to `-1463.12 m`, and free-air gravity spans `-69.28` to `+57.56 mGal`.
2. **Ninety East Ridge (NER, External Validation):** `87.5°E–90.5°E, 11.5°S–8.5°S`, projected to `EPSG:32745` (WGS 84 / UTM Zone 45S). Depth spans `-6361.55 m` to `-1468.70 m`, and free-air gravity spans `-92.82` to `+58.94 mGal`.

### B. Data Sources
**Table I.** Verified data sources, native resolutions, projected grids, and valid cell overlap for ANS and NER.

| Modality | Provider / Product | Native Resolution | Projected Grid | Valid Overlap | Units |
|---|---|---:|---:|---:|---|
| Bathymetry | NOAA CoastWatch ERDDAP `srtm15plus` (`z`) \cite{tozer2019srtm15plus} | `0.004167°` (15 arc-sec) | `462.09 m` (ANS) / `458.96 m` (NER) | `520,108` (ANS) / `519,598` (NER) | `m` |
| Gravity | Scripps TOPEX 1-min free-air gravity \cite{sandwell2014gravity} | `~0.0167°` (1 arc-min) | `1847.00 m` (ANS) / `1821.68 m` (NER) | `99.54%` (ANS) / `98.48%` (NER) | `mGal` |

### C. Quality Control and Spatial Alignment
Gravity is reprojected onto the bathymetry grid using bilinear interpolation. **Resampling does not increase the native information content of the ~4 times coarser gravity source.** Missing or NoData cells are masked rather than zero-filled, and a 1-pixel `binary_erosion` border mask is applied around `NaN` boundaries so finite-difference derivatives never encounter artificial raster-edge cliffs. Each region is subsampled to $N = 150{,}000$ valid interior cells.

## IV. Methodology

### A. Feature Construction
Five features are extracted in projected metric coordinates: (1) bathymetry ($z$), (2) bathymetric slope ($\|\nabla z\|_2$), (3) bathymetric roughness (3×3 local standard deviation), (4) free-air gravity ($g$), and (5) gravity gradient magnitude ($\|\nabla g\|_2$).

### B. Spatial Validation and Models
We evaluate both a single easternmost 20% holdout and **5-block longitudinal spatial cross-validation**, reporting block means and 95% $t$-confidence intervals ($\text{df}=4$). `StandardScaler`, `IsolationForest` (`n_estimators=300`), and `PCA` ($k = \min(3, d-1)$) are fitted strictly on training blocks.

### C. Degradation, Perturbation, and Defense Formulation
- **Gaussian Noise (`E10`):** Isotropic standardized noise ($\sigma = 0.20$).
- **Modality Dropout (`E9`):** Masking bathymetry (`[0, 1, 2]`) or gravity (`[3, 4]`) to the training mean (`0.0` in standardized space) for Combined PCA, or omitting the missing branch in Late Fusion.
- **Raster-Space Resolution Degradation (`E8`):** NaN-aware Gaussian smoothing ($\sigma_{\text{px}} \in \{1.0, 2.0\}$ for `2x` and `4x` coarsening) applied to bathymetry prior to recomputing slope and roughness.
- **Model-Directed Perturbation (`E11`):** Bounded $L_\infty$ PCA residual step ($z_{\text{adv}} = z + \varepsilon \, r / (\|r\|_\infty + 10^{-12})$, $\varepsilon = 0.10$).
- **Defense D (Late-Fusion Score Aggregation, `E12`):** Independent per-modality PCA detectors normalized by training mean error:
  $$S_{\text{late}}(x) = \frac{1}{|M|} \sum_{m \in M} \frac{E_m(x)}{\bar{E}_{m,\text{train}}}$$

## V. Experimental Results

### A. 5-Block Spatial CV: Robustness and Defense Comparison (`E8`–`E12`)
**Table II.** Five-block longitudinal spatial CV results (mean $\pm$ 95% CI; Spearman $\rho$ and top-5% overlap vs. clean).

| Region | Condition | Combined PCA $\rho$ | Combined Top-5% | Late-Fusion $\rho$ | Late-Fusion Top-5% |
|---|---|---:|---:|---:|---:|
| ANS | `noise_0.20` | `0.729 ± 0.131` | `0.552 ± 0.125` | `0.108 ± 0.093` | `0.122 ± 0.077` |
| ANS | `bathy_missing` | `0.296 ± 0.584` | `0.336 ± 0.425` | **`0.904 ± 0.046`** | **`0.630 ± 0.161`** |
| ANS | `gravity_missing` | `-0.085 ± 0.570` | `0.117 ± 0.175` | **`0.317 ± 0.082`** | **`0.438 ± 0.125`** |
| ANS | `res_deg_2x` | `0.997 ± 0.004` | `0.975 ± 0.020` | `0.944 ± 0.028` | `0.714 ± 0.121` |
| ANS | `res_deg_4x` | `0.993 ± 0.009` | `0.958 ± 0.034` | `0.918 ± 0.040` | `0.642 ± 0.156` |
| ANS | `pca_linf_0.10` | `1.000 ± 0.000` | `0.999 ± 0.001` | N/A | N/A |
| NER | `noise_0.20` | `0.441 ± 0.110` | `0.394 ± 0.149` | `0.330 ± 0.180` | `0.361 ± 0.213` |
| NER | `bathy_missing` | `-0.023 ± 0.300` | `0.166 ± 0.137` | **`0.938 ± 0.082`** | **`0.714 ± 0.395`** |
| NER | `gravity_missing` | `0.164 ± 0.249` | `0.125 ± 0.086` | **`0.281 ± 0.238`** | **`0.464 ± 0.404`** |
| NER | `res_deg_2x` | `0.987 ± 0.018` | `0.905 ± 0.118` | `0.963 ± 0.050` | `0.771 ± 0.313` |
| NER | `res_deg_4x` | `0.981 ± 0.025` | `0.887 ± 0.130` | `0.947 ± 0.068` | `0.720 ± 0.384` |
| NER | `pca_linf_0.10` | `0.997 ± 0.001` | `0.986 ± 0.018` | N/A | N/A |

![Bathymetry, free-air gravity, and 5-block out-of-fold Late-Fusion anomaly maps for ANS and NER](../reports/figures/fig1_ans_ner_maps.png)
*Fig. 1. Bathymetry (m), free-air gravity (mGal), and 5-block out-of-fold Late-Fusion anomaly scores for Afanasy Nikitin Seamount (top, UTM 44S) and Ninety East Ridge (bottom, UTM 45S).*

![5-block spatial CV robustness comparison](../reports/figures/fig2_spatial_cv_robustness.png)
*Fig. 2. Five-block spatial CV Spearman rank correlation (mean $\pm$ 95% CI) comparing Combined PCA and Late-Fusion PCA (Defense D) under noise, modality dropout, and 4x raster-space resolution degradation.*

### B. Cross-Region Spatial Transfer (`E13` and `E12`)
On `ANS -> NER`, single-modality PCA transfers cleanly (`0.445` bathymetry, `0.947` gravity), but **Combined PCA collapses to $\rho = -0.134$** (top-5% overlap `0.470`). **Late-Fusion Defense D restores transfer to $\rho = 0.936$** (top-5% overlap `0.957`). On `NER -> ANS`, Combined PCA transfers at $\rho = 0.907$ (top-5% `0.809`), and **Late-Fusion Defense D improves transfer to $\rho = 0.966$** (top-5% `0.892`) (Fig. 3).

![Cross-region spatial transfer comparison](../reports/figures/fig3_cross_region_transfer.png)
*Fig. 3. Cross-region spatial transfer (`ANS -> NER` and `NER -> ANS`) comparing Combined PCA and Late-Fusion PCA against each target region's in-region spatial holdout.*

### C. Gate 2 Geological Validation (Out-of-Fold Peaks)
**Table III.** Cross-reference of 5-block out-of-fold (OOF) top-1% anomaly peaks against published Indian Ocean geological studies.

| Region & Detector | Peak Coordinates & Properties | Published Reference | Status |
|---|---|---|---|
| ANS (`OOF_CombinedPCA`) | `82.90°E–82.91°E, 3.10°S`, `-1826` to `-1889 m`, `+20.3` to `+20.6 mGal` | Summit plateau / guyot scarp \cite{krishna2014ans,paul1990ans} | **Confirmed** |
| ANS (`OOF_LateFusion`) | `82.65°E–82.94°E, 2.28°S–2.46°S`, `-3899` to `-4656 m` | Northern flank / secondary highs \cite{krishna2014ans} | **Partially supported** |
| NER (Both OOF detectors) | `88.56°E–88.94°E, 11.20°S–11.40°S`, `-1846` to `-2905 m`, `+32.0` to `+36.8 mGal` | Ridge crest / bounding scarps \cite{sreejith2013ner} | **Confirmed** (crest/scarps); **Partially supported** (fine fracture zones) |

## VI. Discussion

Early concatenation (`Combined PCA`) learns rigid cross-modality covariance that breaks under missing modalities (`ANS` gravity missing: $\rho = -0.085 \pm 0.570$) and asymmetric domain shift (`ANS -> NER`: $\rho = -0.134$). **Late-Fusion Score Aggregation** decouples modality encoders, eliminating the `ANS -> NER` collapse ($\rho = 0.936$) and stabilizing missing-modality rankings (`0.904` on ANS bathymetry missing; `0.938` on NER bathymetry missing). Under isotropic standardized noise ($\sigma = 0.20$), however, Late Fusion is more sensitive than Combined PCA (`0.108` vs. `0.729` on ANS) because each 2- to 3-dimensional sub-encoder has fewer redundant dimensions to average out noise.

## VII. Limitations

1. **No pixel-level geological ground-truth labels:** Precision, recall, and AUROC are omitted; validation relies on score stability and coordinate cross-referencing against published studies.
2. **Coarse gravity support:** Scripps 1-arc-min gravity (`~1.83 km`) is ~4 times coarser than `SRTM15+` bathymetry (`~460 m`).
3. **Optional magnetics excluded:** Magnetic trackline coverage has not yet passed Gate 1 feasibility and was excluded rather than fabricated.
4. **Linear detectors:** Only Isolation Forest and PCA were evaluated in this CPU baseline; neural autoencoders and adversarial training remain future work.

## VIII. Conclusion

Across two contrasting Indian Ocean volcanic structures (ANS and NER), late-fusion per-modality score aggregation restores cross-region transfer (`ANS -> NER`: $\rho = -0.134$ to $0.936$) and stabilizes missing-modality rankings (`ANS` bathymetry missing: $\rho = 0.296$ to $0.904$; `NER` bathymetry missing: $\rho = -0.023$ to $0.938$) relative to early feature concatenation. At the same time, 5-block spatial CV reveals higher sensitivity to isotropic feature noise under Late Fusion ($\rho = 0.108$ vs. $0.729$ at $\sigma = 0.20$ on ANS), motivating future uncertainty-weighted fusion between decoupled encoders.

## Data and Code Availability

Processing, modeling, 5-block CV (`src/spatial_cv.py`), cross-region transfer (`src/cross_region.py`), defense comparison (`src/defenses.py`), and figure generation (`src/figures.py`) scripts are in `src/` and `scripts/`, with source URLs, access dates, and SHA-256 checksums recorded in `DATA.md` (random seed `42` for sampling and baselines; `7` for noise perturbations).

## References

Verified BibTeX entries are provided in `paper/references.bib`.
