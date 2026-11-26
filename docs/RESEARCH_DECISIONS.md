# Research Decisions Log

| Date | Decision | Rationale | Scope Impact |
|---|---|---|---|
| 2026-11-26 | **Authoritative Geographic Scope: Indian Ocean** | Expand beyond a single Pacific seamount to contrast distinct Indian Ocean seafloor structures and test cross-region generalization. | Programme scope is the **Indian Ocean**; **Afanasy Nikitin Seamount (ANS)** (`EPSG:32744`) and **Ninety East Ridge (NER)** (`EPSG:32745`) are the initial implemented case studies. |
| 2026-11-26 | **Retire Lōʻihi Seamount** | Lōʻihi (Hawaiʻi) lies outside the Indian Ocean programme scope. | Obsolete Lōʻihi references removed from active charter, literature queries, feasibility docs, and starter README; retained only as historical context where noted. |
| 2026-11-26 | **Exclude Magnetics Pending Gate 1** | Magnetic trackline coverage around ANS and NER has not yet passed Gate 1 coverage/quality checks. | Primary fusion uses Bathymetry (`SRTM15+`) + Gravity (Scripps 1-min); magnetics will not be fabricated via unconstrained interpolation. |
| 2026-11-26 | **1-px `binary_erosion` Border Mask** | Coordinate inspection of NER revealed a 9× slope artifact on rotated `NaN` raster edges caused by median-filling before `np.gradient`. | Applied 1-px `binary_erosion` around `NaN` boundaries in `src/geodata.py` so only interior cells with full $3 \times 3$ stencils enter feature arrays. |

