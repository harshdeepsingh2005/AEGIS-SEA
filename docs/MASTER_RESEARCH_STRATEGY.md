# Master Research Strategy — Three-Paper Programme

## 1. Programme Objective
Build a reproducible, scientifically honest evaluation programme for multimodal geophysical anomaly detection across the **Indian Ocean**, separating methodological reliability (Paper 1), adversarial security (Paper 2), and geological structure characterisation (Paper 3).

## 2. Three-Paper Division & Overlap Boundaries

| Paper | Core Research Question | Shared Reuse | Exclusive Scope | Current State |
|---|---|---|---|---|
| **Paper 1 — Reliability** | How do resolution mismatch, missing modalities, isotropic noise, and cross-region shift affect anomaly rankings, and does late-fusion score aggregation stabilize them? | `src/geodata.py`, `src/models.py`, `src/spatial_cv.py`, `src/defenses.py`, `DATA.md` | 5-block spatial CV, `2×`/`4×` raster degradation, modality dropout, `ANS ↔ NER` transfer, late-fusion trade-offs | **Active draft** (`paper/manuscript.pdf`); requires real-data `2×` 5-block CV & reference catalogue completion. |
| **Paper 2 — Adversarial Robustness** | Can physically/instrumentally constrained model-directed perturbations manipulate multimodal geophysical detectors, and do defenses survive adaptive attacks? | Projected ANS/NER grids, spatial blocks, evaluation metrics | Formal 9-field threat models, spatially smooth/patch/trackline attacks, black-box/transfer attacks, adversarial training, adaptive attacks | **Design groundwork only** (`08_adversarial_threat_model_and_defenses.md`); not yet implemented beyond a single $L_\infty$ PCA residual step. |
| **Paper 3 — Geological Characterisation** | What coherent spatial anomaly structures emerge across Indian Ocean seamounts, ridges, and fracture zones, and how do they align with independent geological catalogues? | Projected multi-region grids, OOF anomaly maps | Digitized reference-feature catalogue (`.gpkg`/`.csv`), connected-component / DBSCAN extraction, sensitivity analysis, expanded Indian Ocean regions | **Not yet implemented** beyond coordinate peak checks in Paper 1. |

## 3. Shared Datasets, Code & Go/No-Go Gates
- **Shared Datasets:** `SRTM15+` bathymetry (CC0 / public domain) and Scripps 1-arc-minute free-air marine gravity; raw downloads stay out of Git (`DATA.md` records URLs & SHA-256).
- **Go/No-Go Rule:** No new Indian Ocean region or modality (e.g., magnetics, seismicity) enters any paper without passing Gate 1 (coverage, overlap, native resolution, licence).
- **Authorship & Integrity:** Authors must approve every submitted version; negative results and trade-offs (e.g., Late-Fusion noise sensitivity) are reported transparently; Papers 2 and 3 are never claimed as complete based on Paper 1's shared infrastructure.

