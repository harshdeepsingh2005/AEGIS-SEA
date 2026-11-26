# Authoritative Experiment Status Registry

Status vocabulary: `proposed` | `implemented` | `synthetic-tested` | `real-data-run` | `independently-reproduced` | `manuscript-reported`

| ID | Experiment | Paper | Region(s) | Seed | Status | Output Paths | Known Caveats |
|---|---|---|---|---:|---|---|---|
| **E1–E2** | Single-modality baselines (Bathymetry, Gravity) | Paper 1 | ANS, NER | 42 | `manuscript-reported` | `data/processed/{ans,ner}/baseline_scores.csv` | Unsupervised unusualness scores; no pixel-level ground truth |
| **E5** | Combined early-fusion PCA & Isolation Forest | Paper 1 | ANS, NER | 42 | `manuscript-reported` | `data/processed/{ans,ner}/baseline_scores.csv` | Isolation Forest reported in CSV; Paper 1 tables focus on PCA |
| **E8a** | `2×` raster-space resolution degradation (`sigma=1.0` px) | Paper 1 | ANS, NER | 7 | `manuscript-reported` | `data/processed/spatial_cv_summary.csv`, `robustness.csv` | Gaussian smoothing proxy on bathymetry before derivatives |
| **E8b** | `4×` raster-space resolution degradation (`sigma=2.0` px) | Paper 1 | ANS, NER | 7 | `manuscript-reported` | `data/processed/spatial_cv_summary.csv` | Gaussian smoothing proxy on bathymetry before derivatives |
| **E9** | Modality dropout (Bathymetry missing, Gravity missing) | Paper 1 | ANS, NER | 7 | `manuscript-reported` | `data/processed/spatial_cv_summary.csv` | Combined PCA sets missing features to 0; Late Fusion omits branch |
| **E10** | Standardized Gaussian noise (`sigma=0.20`) | Paper 1 | ANS, NER | 7 | `manuscript-reported` | `data/processed/spatial_cv_summary.csv` | Standardized feature-space noise, not calibrated sensor noise |
| **E11** | Bounded $L_\infty$ PCA residual step (`eps=0.10`) | Paper 1 / 2 | ANS, NER | 7 | `manuscript-reported` | `data/processed/spatial_cv_summary.csv` | Preliminary stress test only; not a full Paper 2 threat model |
| **E12** | Late-Fusion per-modality score aggregation | Paper 1 | ANS, NER | 42/7 | `manuscript-reported` | `data/processed/defense_comparison.csv`, `spatial_cv_summary.csv` | Improves dropout & transfer; degrades under isotropic noise (`0.20`) |
| **E13** | Cross-region transfer (`ANS <-> NER`) | Paper 1 | ANS, NER | 42 | `manuscript-reported` | `data/processed/cross_region_transfer.csv` | Measures agreement with target in-region reference, not ground truth |
| **G2** | Geological reference peak cross-check | Paper 1 / 3 | ANS, NER | 42 | `manuscript-reported` | `data/references/geological_features.csv`, `data/processed/reference_matches.csv` | Bounding-box spatial matching against published studies |
| **E3** | Magnetic modality integration | Backlog | TBD | — | `proposed` | — | Excluded until Gate 1 coverage/quality passes |
| **E4** | Seismicity modality Gate 1 check (USGS FDSN 1990–2026) | Backlog | ANS, NER, CARL | — | `real-data-run` | USGS FDSN count API | **NO-GO** on ANS (`7` events) & NER (`4` events); **GO** candidate on CARL (`201` events) |
| **E6** | Nonlinear MLP Autoencoder + 3-seed uncertainty + Defense C | Paper 1 / 2 | ANS, NER | 42–44 | `real-data-run` | `data/processed/ae_and_uncertainty.csv` | Confirms Late-Fusion AE fixes dropout (`0.959`/`0.995`); noise aug lowers ensemble std but not ANS noise drop |
| **E14** | Environmental strata (slope & depth regimes) | Paper 1 | ANS, NER | 7 | `real-data-run` | `data/processed/environmental_strata.csv` | Steep scarps more noise-resilient (`NER 0.835 vs 0.338`) but worst-stratum under `bathy_missing` on ANS (`0.648` top-5%) |
| **P2-ADV** | Paper 2 formal threat models (`TM-1`, `TM-2`, `TM-4`, `TM-5`) & adaptive eval | Paper 2 | ANS, NER | 7 | `manuscript-reported` | `experiments/paper_02_adversarial/results/adversarial_benchmark.csv`, `manuscripts/paper_02/manuscript.pdf` | ANS Late Fusion shows 32.5% adaptive suppression, 58.9% random $L_\infty$, and 6.6% `TM-5` transfer suppression |
| **P3-CLU** | Paper 3 connected-component extraction & threshold sensitivity (6 regions) | Paper 3 | ANS, NER, CARL, CHAG, BROK, RTJ | 42 | `manuscript-reported` | `experiments/paper_03_geological/results/anomaly_clusters.csv`, `manuscripts/paper_03/manuscript.pdf` | Top-1% coherent clusters: ANS (18), NER (16), CHAG (11), BROK (11), CARL (2), RTJ (2) |

