# AEGIS-SEA --- Detailed Remaining Work and Research Completion Backlog

**Repository:** https://github.com/harshdeepsingh2005/AEGIS-SEA\
**Reviewed branch:** `main`\
**Review basis:** Repository files and code inspected on 26 November
2026, plus the uploaded four-page manuscript PDF.\
**Purpose:** A practical, evidence-conscious checklist of work still
required to make the existing ANS/NER case-study experiments reproducible and
publication-ready within the wider Indian Ocean research scope, and to
build the planned three-paper research programme.

------------------------------------------------------------------------

## 0. How to read this document

This backlog separates:

-   **Existing / reported:** Present in the repository or explicitly
    reported in the manuscript. This does not independently certify that
    every result has been regenerated from raw data.
-   **Needs verification:** A claim or artifact exists, but its
    provenance, implementation, or reproducibility needs to be checked.
-   **Not yet implemented / not evidenced:** The inspected repository
    does not establish that the work has been completed.
-   **Future research:** Work needed for the proposed second and third
    papers, not a defect in the current Paper 1 draft.

Do not convert a task to complete merely because a CSV, figure,
manuscript statement, or smoke test exists. A task is complete when its
inputs, code, configuration, outputs, and interpretation can be traced
and reproduced.

## 1. Executive assessment

The repository already contains a useful ANS/NER case-study foundation for a wider Indian Ocean research programme:

-   SRTM15+ bathymetry and Scripps 1-arc-minute free-air gravity are
    documented for Afanasy Nikitin Seamount (ANS) and a Ninety East
    Ridge (NER) segment.
-   Five features are described: bathymetry, bathymetric slope,
    bathymetric roughness, free-air gravity, and gravity-gradient
    magnitude.
-   PCA reconstruction and Isolation Forest baselines are implemented.
-   A five-block longitudinal spatial evaluation is implemented.
-   Noise, modality-dropout, resolution-degradation and PCA-residual
    perturbation experiments are represented in code.
-   A late-fusion per-modality PCA score aggregation defence is
    implemented.
-   Cross-region transfer and figure-generation scripts are present.
-   Processed result summaries and a four-page manuscript are present.

**The immediate task is not to start again.** Preserve the current
ANS/NER case-study baseline, verify the reported results, correct the
scientific and documentation inconsistencies, and then extend the
research to additional Indian Ocean areas in controlled stages.

### Highest-priority concerns

1.  Some research documentation still contains Lōʻihi as a study-area
    candidate, while the current code, processed data and manuscript
    describe ANS and NER. The authoritative programme scope is the wider
    Indian Ocean; ANS and NER are current case studies within it.
2.  The manuscript discusses 2× and 4× resolution degradation, but the
    reported five-block result table contains only 4× results.
3.  A synthetic smoke test that checks 2× and 4× pipeline statuses does
    not prove that both real-data experiments have been completed.
4.  Cross-region transfer measures agreement with an in-region target
    reference model; it should not be described as direct geological
    accuracy or fully target-independent performance.
5.  Geological correspondence claims need a reproducible
    reference-feature catalogue and explicit spatial matching evidence.
6.  The current spatial validation needs stronger documentation of block
    geometry, spatial dependence, model selection and uncertainty.
7.  The present adversarial experiment is a bounded PCA-residual
    perturbation, not a complete adversarial-security evaluation.
8.  The current paper has a short related-work section and needs fuller
    positioning, limitations, reproducibility detail and venue-specific
    formatting.

------------------------------------------------------------------------

# PART I --- STABILISE THE EXISTING REPOSITORY

## 2. Establish one authoritative project scope

**Priority: P0 --- do before new experiments**

### 2.1 Establish the Indian Ocean-wide geographic scope

The overall geographical scope of AEGIS-SEA is the **Indian Ocean**.
The current implementation and manuscript use two specific case-study
areas within that wider scope:

- Afanasy Nikitin Seamount (ANS).
- Ninety East Ridge (NER).

These two areas are the current experimental foundation; they are not
the geographical boundary of the project and do not, by themselves,
represent complete Indian Ocean coverage. The research documentation
also contains Lōʻihi references. Lōʻihi is outside the Indian Ocean and
must not be presented as an Indian Ocean study area.

Tasks:

- [ ] Update `01_project_charter.md` to state that the overall
  geographical scope is the Indian Ocean.
- [ ] Describe ANS and NER as the current case studies, not as the
  complete project scope.
- [ ] Update the dataset feasibility document to distinguish the
  Indian Ocean-wide programme from the two currently implemented
  case-study datasets.
- [ ] Search the complete repository for `Loihi`, `Lōʻihi`, `Lō‘ihi`,
  and other spelling variants.
- [ ] Classify every occurrence as historical context, an out-of-scope
  candidate, or obsolete text. Do not retain Lōʻihi as an Indian Ocean
  candidate.
- [ ] Create an Indian Ocean region inventory that records candidate
  seamounts, ridges, plateaus, fracture zones and other relevant
  geomorphic settings, without implying they have already been analysed.
- [ ] For every proposed additional region, define a study polygon and
  complete the data-feasibility gate before adding it to experiments.
- [ ] Ensure README, charter, data documentation, experiment protocols
  and manuscript distinguish programme scope from actual data coverage.
- [ ] Record the scope decision and date in
  `docs/RESEARCH_DECISIONS.md`.

**Acceptance criteria:** All top-level project documents identify the
Indian Ocean as the programme's geographic scope; ANS and NER are
labelled as the current case studies; no document implies that the
existing results cover the entire Indian Ocean; and no out-of-region
location is silently included.

### 2.2 Define the three-paper programme

Create `docs/MASTER_RESEARCH_STRATEGY.md` containing:

-   [ ] Overall programme objective.
-   [ ] The distinct research question for each paper.
-   [ ] What each paper can reuse from the shared pipeline.
-   [ ] What experiments belong exclusively to each paper.
-   [ ] Shared datasets and their licences.
-   [ ] Shared code and versioning strategy.
-   [ ] Overlap boundaries to avoid publishing the same contribution
    three times.
-   [ ] Intended publication venue options and the rationale for each.
-   [ ] Dependencies and go/no-go criteria.
-   [ ] Authorship, contribution and research-integrity process.

Suggested division:

  -----------------------------------------------------------------------
  Paper                   Main contribution       Current state
  ----------------------- ----------------------- -----------------------
  Paper 1 --- Reliability Resolution mismatch,    Existing foundation;
                          missing modalities,     verification and
                          score stability,        completion required
                          spatial and             
                          cross-region            
                          evaluation, late fusion 

  Paper 2 --- Adversarial Explicit threat models, Design groundwork;
  robustness              constrained attacks,    substantial
                          adaptive evaluation and implementation required
                          defence trade-offs      

  Paper 3 --- Geological  Spatial anomaly         Partial outputs;
  characterisation        structures, geological  validation and analysis
                          reference comparison,   framework required
                          clustering and          
                          uncertainty-aware       
                          interpretation          
  -----------------------------------------------------------------------

Do not claim that Papers 2 or 3 are implemented simply because shared
infrastructure exists.

------------------------------------------------------------------------

## 3. Repository hygiene and reproducible environment

**Priority: P0**

### 3.1 Remove tracked Python cache files

The repository tree includes compiled files under `src/__pycache__/`,
although `.gitignore` already contains cache exclusions.

Tasks:

-   [ ] Confirm which cache files are tracked using `git ls-files`.
-   [ ] Remove tracked cache files from the Git index.
-   [ ] Keep `__pycache__/` and `*.py[cod]` in `.gitignore`.
-   [ ] Check for `.DS_Store`, temporary notebooks, editor files, local
    logs and large accidental artifacts.
-   [ ] Confirm that removing cache files does not change source
    execution.

Suggested commands:

``` bash
git ls-files | grep -E '(__pycache__|\.py[co]$)'
git rm -r --cached src/__pycache__
git status --short
```

Commit separately with a clear maintenance message.

### 3.2 Make the environment reproducible

-   [ ] Inspect `requirements.txt` for unpinned or incompatible
    dependencies.
-   [ ] Record the Python version used for the published experiments.
-   [ ] Create a clean-environment installation test.
-   [ ] Record GDAL, Rasterio, PROJ, NumPy, SciPy, scikit-learn and
    pandas versions.
-   [ ] Add a tested setup guide for macOS Apple Silicon, including the
    current MacBook Air M4 environment.
-   [ ] Add a CPU-only execution profile with conservative memory use.
-   [ ] Ensure scripts do not rely on files or paths outside the
    repository without documenting them.
-   [ ] Add a single command or documented command sequence to reproduce
    each result family.
-   [ ] Save configuration files and random seeds alongside every
    experiment.
-   [ ] Record failed runs rather than silently discarding them.

### 3.3 Add continuous integration

-   [ ] Run formatting and lint checks.
-   [ ] Run unit tests on every pull request.
-   [ ] Run the synthetic smoke test in CI.
-   [ ] Add small deterministic tests for feature extraction,
    missing-data masks, scoring, and metrics.
-   [ ] Keep large real-data experiments out of routine CI; provide a
    separate manual or scheduled workflow.
-   [ ] Add a release checklist for tagged research versions.

**Acceptance criteria:** A new machine can install the environment and
run the small synthetic pipeline test from documented instructions.

------------------------------------------------------------------------

## 4. Create an authoritative experiment-status registry

**Priority: P0**

The README, source code, manuscript and result CSVs need one shared
status vocabulary.

Create `docs/EXPERIMENT_STATUS.md` or
`experiments/experiment_registry.csv`.

For each experiment record:

-   Experiment ID and name.
-   Paper association.
-   Research question.
-   Input dataset version and checksums.
-   Code commit.
-   Configuration file.
-   Region.
-   Spatial split version.
-   Random seed.
-   Status: proposed, implemented, synthetic-tested, real-data-run,
    independently-reproduced, manuscript-reported.
-   Output paths.
-   Known caveats.
-   Person responsible.
-   Date last verified.

### 4.1 Initial status audit

  -----------------------------------------------------------------------
  Experiment              Evidence in inspected   Remaining work
                          repository              
  ----------------------- ----------------------- -----------------------
  Bathymetry-only         Baseline code and       Regenerate, archive
  baseline                manuscript methodology  configuration and
                                                  verify outputs

  Gravity-only baseline   Baseline code and       Regenerate and verify
                          manuscript methodology  

  Combined early-fusion   Code and reported       Verify end-to-end
  PCA                     results                 provenance

  Isolation Forest        Code and reported       Ensure paper reports
                          baseline                the relevant results,
                                                  not only PCA

  2× degradation          Code path and synthetic Establish and report
                          smoke-test condition    real-data 2× result
                          are present             

  4× degradation          Five-block summary      Reproduce and archive
                          reports results         raw block-level outputs

  Gaussian noise          Five-block results      Verify noise
                          reported                generation, seeds and
                                                  comparable conditions

  Bathymetry dropout      Five-block results      Verify exact
                          reported                missingness and scoring
                                                  semantics

  Gravity dropout         Five-block results      Verify exact
                          reported                missingness and scoring
                                                  semantics

  PCA L-infinity residual Five-block combined-PCA Define its threat model
  perturbation            results reported        and avoid overstating
                                                  as a general
                                                  adversarial attack

  Late-fusion defence     Code and results        Reproduce, test edge
                          reported                cases and report
                                                  clean-data trade-offs

  Cross-region transfer   Code and result         Clarify target
                          summaries reported      reference,
                                                  preprocessing and
                                                  transfer interpretation

  Geological reference    Manuscript table and    Build reproducible
  comparison              citations               reference inventory and
                                                  matching workflow

  Magnetics               Excluded in manuscript  Keep excluded until
                          due to feasibility      coverage, quality and
                                                  provenance pass a
                                                  formal gate
  -----------------------------------------------------------------------

**Important:** The smoke test validates pipeline mechanics on synthetic
rasters. It does not establish that the same experiment was run
successfully on the ANS and NER source datasets.

------------------------------------------------------------------------

# PART II --- COMPLETE AND VERIFY PAPER 1

## 5. Paper 1: Reliability under resolution mismatch and sensor degradation

**Priority: P0 --- closest to a submission-ready research contribution**

### 5.1 Reproduce the existing ANS/NER baseline

-   [ ] Retrieve or regenerate the exact raw bathymetry and gravity
    files.
-   [ ] Verify download URLs, access dates, product versions and
    checksums against `DATA.md`.
-   [ ] Confirm the downloaded files match the files used to produce the
    current processed outputs.
-   [ ] Run the preprocessing pipeline from raw inputs.
-   [ ] Regenerate feature arrays for ANS and NER.
-   [ ] Compare regenerated metadata with committed metadata.
-   [ ] Confirm projected CRS values: EPSG:32744 for ANS and EPSG:32745
    for NER.
-   [ ] Confirm units and sign conventions for depth and gravity.
-   [ ] Confirm the valid-cell masks and the 150,000-cell sampling
    process.
-   [ ] Regenerate baseline scores and compare them with committed CSVs.
-   [ ] Regenerate figures and compare them with the manuscript figures.
-   [ ] Record any discrepancy rather than manually editing a result to
    match the manuscript.

### 5.2 Audit the five features

The manuscript describes:

1.  Bathymetry, z.
2.  Bathymetric slope.
3.  Bathymetric roughness using a 3×3 local standard deviation.
4.  Free-air gravity.
5.  Gravity-gradient magnitude.

Tasks:

-   [ ] Document the exact mathematical definition of each feature.
-   [ ] Confirm derivatives are calculated in projected metric
    coordinates.
-   [ ] Verify pixel spacing is used correctly in gradients.
-   [ ] Confirm the roughness window and edge handling.
-   [ ] Confirm nodata propagation and masking.
-   [ ] Check whether interpolation/resampling introduces correlated
    samples.
-   [ ] Produce per-feature distribution and spatial maps.
-   [ ] Document the native resolution of each input separately from the
    output grid spacing.
-   [ ] Explain that resampling gravity to the bathymetry grid does not
    create new gravity information.
-   [ ] Assess whether gravity-gradient magnitude is meaningful at the
    source gravity resolution.

### 5.3 Complete the resolution-degradation experiment matrix

The manuscript describes 2× and 4× raster-space degradation. The current
five-block summary reports 4× results.

Tasks:

-   [ ] Run 2× degradation on ANS real data.
-   [ ] Run 2× degradation on NER real data.
-   [ ] Re-run 4× degradation on both regions from the documented source
    inputs.
-   [ ] Save per-block results for every region and degradation factor.
-   [ ] Record the Gaussian smoothing parameters and the relationship
    between smoothing and effective resolution.
-   [ ] Recompute bathymetric slope and roughness after degrading
    bathymetry.
-   [ ] Ensure the clean and degraded samples are geographically
    matched.
-   [ ] Check how invalid cells are excluded and whether the sample
    count changes.
-   [ ] Report the number of valid samples in each condition.
-   [ ] Add uncertainty intervals across spatial blocks.
-   [ ] Plot degradation curves for both Combined PCA and Late Fusion.
-   [ ] Do not describe a 2× result as complete until real-data outputs
    are saved.

**Required outputs:**

``` text
experiments/paper_01_reliability/
  configs/resolution_degradation.yaml
  results/resolution_degradation_blocks.csv
  results/resolution_degradation_summary.csv
  figures/resolution_degradation_curves.png
  logs/
```

### 5.4 Audit modality dropout

-   [ ] Confirm that the missing modality is represented consistently in
    each model.
-   [ ] Explain why Combined PCA replaces missing standardized features
    with zero.
-   [ ] Explain why Late Fusion omits the missing branch.
-   [ ] Check whether this comparison is fair and what operational
    missingness scenario it represents.
-   [ ] Add both single-modality and, if scientifically justified,
    multiple-modality missingness.
-   [ ] Distinguish complete modality absence from spatially incomplete
    coverage.
-   [ ] Test realistic spatially clustered gaps, not only whole-modality
    removal.
-   [ ] Report clean-data performance and missing-data performance
    together.
-   [ ] Include the substantial loss under gravity dropout rather than
    presenting only the strongest bathymetry-dropout results.

### 5.5 Audit Gaussian measurement noise

-   [ ] State that σ = 0.20 is in standardized feature space.
-   [ ] Explain why that magnitude is relevant to the research question.
-   [ ] Test additional magnitudes only where justified and
    pre-specified.
-   [ ] Consider modality-specific noise rather than assuming identical
    noise distributions across features.
-   [ ] Include a clean control.
-   [ ] Save seeds and noise configuration.
-   [ ] Report the observed Late-Fusion sensitivity as a central
    limitation/trade-off.
-   [ ] Avoid implying that standardized Gaussian noise represents a
    calibrated physical sensor-error model.

### 5.6 Improve spatial validation

The current implementation partitions sampled coordinates into five
longitudinal blocks.

Tasks:

-   [ ] Save the actual block assignment for every sampled cell.
-   [ ] Export block polygons or spatial boundaries.
-   [ ] Plot the five blocks on each study region.
-   [ ] Report sample count and geographic extent per block.
-   [ ] Check for uneven block sizes and spatial gaps.
-   [ ] Estimate spatial autocorrelation ranges for relevant features
    and/or residual scores.
-   [ ] Discuss whether the block width is sufficient to reduce spatial
    dependence.
-   [ ] Test alternative block orientations or block sizes where
    feasible.
-   [ ] Consider repeated spatial partitions.
-   [ ] Separate model-selection validation from final held-out
    evaluation if hyperparameter tuning is introduced.
-   [ ] Keep preprocessing fitted on training data only.
-   [ ] Report uncertainty using spatial blocks as the independent
    resampling unit, not individual neighbouring pixels.

### 5.7 Clarify cross-region transfer claims

The current cross-region implementation compares a source-trained
model's target-region scores against scores from an in-region target
model.

That measures **agreement with an in-region reference ranking**. It is
not direct geological accuracy and should not be described as proof that
the source-trained model has discovered the correct target-region
anomalies.

Tasks:

-   [ ] Document exactly how the source model is fitted.
-   [ ] Document exactly how the target in-region reference is fitted.
-   [ ] Confirm which target-region samples are used for reference
    fitting and comparison.
-   [ ] State explicitly that the in-region model is a reference
    ranking, not ground truth.
-   [ ] Report source-to-target and target-to-source results separately.
-   [ ] Add a no-target-adaptation evaluation description.
-   [ ] Ensure target-domain statistics are not used to tune the source
    model in a way that would be unavailable at deployment.
-   [ ] Compare single-modality, Combined PCA and Late Fusion under the
    same evaluation design.
-   [ ] Report Spearman correlation and top-5% overlap with clear
    definitions.
-   [ ] Add limitations for only having two geographic regions.

### 5.8 Audit the late-fusion defence

The current method fits separate PCA models for bathymetry and gravity,
normalizes reconstruction errors by training mean error, then averages
available modality scores.

Tasks:

-   [ ] Document the normalization formula and its motivation.
-   [ ] Test stability when a modality has very low or near-zero
    training reconstruction error.
-   [ ] Test whether score scaling is dominated by outliers.
-   [ ] Compare equal weighting against justified alternative weighting
    schemes.
-   [ ] Include clean-data ranking stability and noise sensitivity.
-   [ ] Test multiple missingness patterns.
-   [ ] Add modality ablations.
-   [ ] Test sensitivity to feature scaling and PCA component count.
-   [ ] Record the number of samples scored by each condition.
-   [ ] Avoid claiming that the defence universally improves robustness:
    the reported Gaussian-noise results show a meaningful trade-off.

### 5.9 Strengthen geological reference validation

The manuscript reports correspondence with ANS summit/guyot scarps,
northern highs and NER ridge scarps.

The current manuscript does not provide enough structured evidence for
another researcher to reproduce the full matching procedure.

Tasks:

-   [ ] Create a reference-feature catalogue.
-   [ ] Give every reference feature a stable ID.
-   [ ] Record the source paper, relevant page, figure, table or map.
-   [ ] Record the geometry or coordinate range and its source.
-   [ ] Record positional uncertainty where available.
-   [ ] Record feature type and confidence.
-   [ ] Separate broad regional correspondence from precise feature
    identification.
-   [ ] Save OOF anomaly peak coordinates and score ranks.
-   [ ] Define the spatial matching distance or overlap rule before
    evaluating.
-   [ ] Calculate distance-to-reference and/or polygon overlap where the
    reference geometry supports it.
-   [ ] Record false matches and unmatched high-score clusters.
-   [ ] Include uncertainty in the map.
-   [ ] Have a domain-informed reviewer inspect the interpretation if
    possible.
-   [ ] Use "consistent with" or "corresponds spatially to" where
    evidence does not establish a confirmed geological identity.
-   [ ] Do not describe anomaly scores as probabilities or discoveries.

Suggested outputs:

``` text
data/references/geological_features.csv
data/references/geological_features.gpkg
experiments/paper_01_reliability/results/reference_matches.csv
experiments/paper_01_reliability/figures/geological_reference_overlay.png
```

### 5.10 Improve Paper 1 manuscript

The uploaded four-page manuscript has a clear central result and a
useful limitations section. It is not yet a complete, fully auditable
submission package.

-   [ ] Expand related work beyond the current short overview.
-   [ ] Explain the precise research gap relative to prior multimodal
    geophysical mapping and anomaly-detection work.
-   [ ] Verify each citation against the original publication.
-   [ ] Add a clearer description of the data retrieval and
    preprocessing process.
-   [ ] Include enough detail to reproduce feature construction.
-   [ ] Explain the five-block split design and its limitations.
-   [ ] Add the real-data 2× degradation results if completed.
-   [ ] Clarify that reported rankings are relative to clean-input
    anomaly rankings.
-   [ ] Explain why rank stability is useful and what it cannot
    establish.
-   [ ] Add more detail about uncertainty intervals and the small number
    of spatial blocks.
-   [ ] Include the full geological-reference matching method.
-   [ ] Explain the target-reference nature of cross-region transfer.
-   [ ] Add a limitations paragraph on the two-region sample and
    generalisability.
-   [ ] Add a data/code availability statement with an exact
    reproducibility path.
-   [ ] Check author names, affiliations, contribution statements and
    corresponding-author details.
-   [ ] Check all table and figure references.
-   [ ] Check equations, subscripts, units, Greek symbols and PDF
    typography.
-   [ ] Format to the selected journal or conference template.
-   [ ] Add supplementary material for detailed protocols and expanded
    result tables.

------------------------------------------------------------------------

# PART III --- BUILD PAPER 2: ADVERSARIAL ROBUSTNESS

## 6. Paper 2: Adversarial robustness of multimodal geophysical anomaly detection

**Priority: P1 --- major new research implementation**

The current repository contains a threat-model document and a bounded
PCA residual perturbation. That is a useful starting point, but it is
not yet a complete adversarial evaluation.

### 6.1 Define the threat model before implementing attacks

For each attack, define:

-   [ ] Attacker knowledge: white-box, score-based black-box or
    transfer.
-   [ ] Attacker access: bathymetry, gravity, or both.
-   [ ] Spatial support: pixel, patch, trackline or regional area.
-   [ ] Perturbation units and bounds.
-   [ ] Spatial smoothness constraints.
-   [ ] Physical plausibility constraints.
-   [ ] Coverage-mask constraints.
-   [ ] Attacker objective.
-   [ ] Attack success metric.
-   [ ] Clean and non-targeted controls.
-   [ ] Held-out evaluation design.

Do not call arbitrary noise an adversarial attack.

### 6.2 Implement attack families

Potential experiments, subject to scientific justification:

-   [ ] Bounded feature-space score manipulation.
-   [ ] Spatially smooth bathymetry perturbations.
-   [ ] Gravity bias and structured perturbations.
-   [ ] Patch-based perturbations.
-   [ ] Multi-modality coordinated perturbations.
-   [ ] Missingness-pattern manipulation.
-   [ ] Transfer attacks between PCA and Isolation Forest where
    meaningful.
-   [ ] Black-box attacks if the threat model includes limited model
    access.

For every attack:

-   [ ] Save original input and perturbed input or a reproducible
    perturbation representation.
-   [ ] Save the attack configuration.
-   [ ] Save the perturbation norm and spatial footprint.
-   [ ] Save clean and attacked score maps.
-   [ ] Report whether the perturbation stayed within the specified
    constraints.

### 6.3 Implement defence comparisons

Compare, where justified:

-   [ ] Existing Late-Fusion score aggregation.
-   [ ] Modality dropout during training for models that support
    training.
-   [ ] Uncertainty-aware modality weighting.
-   [ ] Robust loss or robust training.
-   [ ] Adversarial training.
-   [ ] Input-quality and coverage checks.
-   [ ] Defence combinations.

For each defence:

-   [ ] Evaluate clean-data performance.
-   [ ] Evaluate each attack family.
-   [ ] Evaluate multiple perturbation budgets.
-   [ ] Measure worst-case degradation.
-   [ ] Measure recovery relative to the undefended model.
-   [ ] Report computational overhead.
-   [ ] Report any loss of sensitivity to genuine anomalies.
-   [ ] Test adaptive attacks designed with knowledge of the defence.

### 6.4 Paper 2 required outputs

``` text
experiments/paper_02_adversarial/
  threat_models/
  configs/
  attacks/
  defenses/
  results/
  figures/
  logs/
manuscripts/paper_02/
```

Minimum publication evidence:

-   A clearly specified threat model.
-   At least one meaningful model-directed attack per claimed attack
    setting.
-   Matched clean and non-targeted controls.
-   A reproducible attack budget.
-   Defence comparison under the same evaluation design.
-   Adaptive evaluation of the proposed defence.
-   Clean-data trade-off analysis.
-   Reproducible scripts and configurations.

------------------------------------------------------------------------

# PART IV --- BUILD PAPER 3: GEOLOGICAL CHARACTERISATION

## 7. Paper 3: Geological characterisation using multimodal anomaly structures

**Priority: P1 --- depends on reference-data and spatial-validation
work**

The current manuscript identifies anomaly peaks that correspond
spatially with published geological descriptions. Paper 3 needs to go
further than plotting the highest anomaly scores.

### 7.1 Build a defensible geological reference dataset

-   [ ] Identify published maps and surveys for ANS and NER.
-   [ ] Record source, scale, date, coordinate system and positional
    accuracy.
-   [ ] Digitise reference geometries only when the source supports it.
-   [ ] Preserve the original reference and the digitisation method.
-   [ ] Distinguish named features from inferred boundaries.
-   [ ] Assign confidence levels.
-   [ ] Identify regions without sufficient reference coverage.
-   [ ] Record where shipborne multibeam or other high-resolution data
    could provide independent validation.
-   [ ] Do not treat the absence of a mapped feature as evidence that no
    feature exists.

### 7.2 Develop anomaly-region extraction

-   [ ] Define a reproducible thresholding method.
-   [ ] Compare top 1%, top 5% and other justified thresholds.
-   [ ] Test connected-component extraction.
-   [ ] Test spatial clustering methods such as DBSCAN or HDBSCAN only
    if the data density and distance metric support them.
-   [ ] Evaluate sensitivity to threshold and neighbourhood parameters.
-   [ ] Record cluster area, perimeter, shape and score distribution.
-   [ ] Separate isolated high-score cells from coherent spatial
    structures.
-   [ ] Avoid choosing parameters solely because they produce visually
    attractive maps.

### 7.3 Characterise anomaly regions

For each extracted region:

-   [ ] Calculate location and spatial extent.
-   [ ] Calculate depth range and local relief.
-   [ ] Calculate slope and roughness summaries.
-   [ ] Calculate gravity anomaly and gravity-gradient summaries.
-   [ ] Record coverage and missingness.
-   [ ] Record model agreement/disagreement.
-   [ ] Record uncertainty or stability under perturbation.
-   [ ] Compare with geological reference features.
-   [ ] Identify whether the structure is supported by bathymetry only,
    gravity only or both.
-   [ ] Keep statistical anomaly, geological interpretation and causal
    explanation separate.

### 7.4 Expand geographic validation carefully

-   [ ] Complete a coverage and quality audit before adding regions.
-   [ ] Select regions based on scientific contrast and data
    suitability, not model results.
-   [ ] Define region boundaries before examining final anomaly maps.
-   [ ] Document tectonic and geological rationale.
-   [ ] Use consistent processing where possible.
-   [ ] Record where source products or resolutions differ.
-   [ ] Treat new regions as external validation when appropriate.
-   [ ] Do not assume that a model transfers simply because two regions
    are both seamounts or ridges.

### 7.5 Paper 3 required outputs

``` text
experiments/paper_03_geological/
  regions/
  configs/
  detection/
  clustering/
  validation/
  results/
  figures/
manuscripts/paper_03/
```

Minimum evidence:

-   A documented reference catalogue.
-   Reproducible anomaly-region extraction.
-   Sensitivity analysis for thresholds and clustering.
-   Quantitative spatial comparison with available reference geometries.
-   Uncertainty and coverage maps.
-   Geological interpretation that distinguishes evidence from
    hypotheses.

------------------------------------------------------------------------

# PART V --- SHARED DATA AND SOFTWARE INFRASTRUCTURE

## 8. Data-feasibility audit for expanded regions

**Priority: P1**

To extend beyond the current ANS and NER case studies while remaining
within the Indian Ocean scope, complete a separate data-feasibility
assessment for each additional candidate region.

For each candidate region:

-   [ ] Define a scientific rationale.
-   [ ] Define a fixed study polygon.
-   [ ] Identify bathymetry sources and native resolution.
-   [ ] Identify gravity sources and native resolution.
-   [ ] Investigate magnetics only if coverage is plausible.
-   [ ] Investigate backscatter only if a suitable product exists.
-   [ ] Investigate seismicity only with documented catalogue
    completeness and time windows.
-   [ ] Calculate each modality's spatial footprint.
-   [ ] Calculate pairwise and all-modality overlap.
-   [ ] Record survey identifiers and acquisition dates.
-   [ ] Record native CRS, units and uncertainty.
-   [ ] Record source processing level.
-   [ ] Record licence and redistribution rights.
-   [ ] Calculate effective resolution and do not infer it from output
    pixel size alone.
-   [ ] Produce a go/no-go report.

Recommended deliverables:

``` text
data/metadata/data_inventory.csv
data/metadata/coverage_summary.csv
data/metadata/resolution_comparison.csv
reports/data_feasibility/
  coverage_maps/
  regional_feasibility_report.md
```

Do not add a modality to the model simply to make the system appear
multimodal. It must pass the data-quality and coverage gate.

## 9. Shared pipeline architecture

**Priority: P1 --- after baseline reproducibility is established**

The existing `src/` modules should remain usable. Refactor incrementally
rather than rewriting everything at once.

Suggested logical components:

``` text
src/
  preprocessing/
  features/
  models/
  fusion/
  spatial_validation/
  robustness/
  adversarial/
  clustering/
  evaluation/
  visualization/
```

Tasks:

-   [ ] Separate data ingestion from preprocessing.
-   [ ] Separate feature extraction from model fitting.
-   [ ] Separate model fitting from scoring.
-   [ ] Separate score evaluation from geological interpretation.
-   [ ] Make each experiment configuration-driven.
-   [ ] Use consistent input/output schemas.
-   [ ] Add typed metadata and explicit units where practical.
-   [ ] Add model and data version identifiers to every result.
-   [ ] Add structured logging.
-   [ ] Ensure a failed run cannot silently overwrite a previous valid
    result.
-   [ ] Keep paper-specific experiment scripts separate from shared
    scientific primitives.
-   [ ] Add regression tests before refactoring existing functions.

### 9.1 Experiment tracking

For each run, store:

-   Experiment ID.
-   Git commit hash.
-   Dataset version/checksum.
-   Region and boundary version.
-   Feature configuration.
-   Model configuration.
-   Split assignment.
-   Random seed.
-   Software environment.
-   Start/end time.
-   Status and error information.
-   Result file paths.

A lightweight JSON/CSV registry is acceptable initially. Adopt a more
extensive tracking system only if it solves an actual collaboration or
reproducibility problem.

------------------------------------------------------------------------

# PART VI --- MANUSCRIPTS, PUBLICATION AND RELEASE

## 10. Literature and novelty verification

**Priority: P0 for Paper 1; P1 for Papers 2 and 3**

-   [ ] Build a literature matrix for each paper.
-   [ ] Include closely related geophysical anomaly-detection studies.
-   [ ] Include multimodal fusion and missing-modality studies.
-   [ ] Include spatial cross-validation and spatial leakage research.
-   [ ] Include domain generalisation and transfer evaluation.
-   [ ] Include adversarial robustness studies relevant to
    scientific/geospatial data.
-   [ ] Include geological mapping and seamount characterisation
    studies.
-   [ ] Record each paper's method, data, evaluation, limitations and
    contribution.
-   [ ] Verify all references from original publisher or repository
    records.
-   [ ] Check that the novelty claim is not simply "we applied ML to
    bathymetry and gravity."
-   [ ] State what is technically new and what is an application or case
    study.
-   [ ] Avoid claims of first-ever work without a defensible systematic
    search.

## 11. Submission preparation

For each manuscript:

-   [ ] Select a target venue based on scope and evidence.
-   [ ] Read the current author instructions.
-   [ ] Check article type and page/word limits.
-   [ ] Prepare figures at the required resolution and format.
-   [ ] Check reference style.
-   [ ] Prepare supplementary methods and expanded tables.
-   [ ] Prepare code and data availability statements.
-   [ ] Prepare author contribution statements.
-   [ ] Confirm all authors approve the submitted version.
-   [ ] Disclose limitations and negative results.
-   [ ] Check for overlap between the three manuscripts.
-   [ ] Prepare a cover letter only after the venue is selected.

## 12. Public reproducibility release

Before a public research release:

-   [ ] Confirm data redistribution rights.
-   [ ] Remove private credentials, tokens and personal paths.
-   [ ] Add a clear software licence.
-   [ ] Add citation instructions.
-   [ ] Add a data citation and provenance statement.
-   [ ] Add environment/setup instructions.
-   [ ] Add commands to reproduce each figure and table.
-   [ ] Include configuration files.
-   [ ] Include small sample data only when legally permitted.
-   [ ] Include checksums and retrieval instructions for data that
    cannot be redistributed.
-   [ ] Tag the exact source commit used for the manuscript.
-   [ ] Archive the release in a durable research repository if
    appropriate.

------------------------------------------------------------------------

# PART VII --- EXECUTION ORDER

## 13. Recommended work sequence

The following is a dependency-based sequence, not a claim that all work
can be completed in a fixed number of days. The actual duration depends
on data retrieval, compute, collaborator availability and how many
experiments need to be rerun.

### Phase 0 --- Scope and repository integrity

-   [ ] Confirm and document the Indian Ocean-wide programme scope.
-   [ ] Label ANS and NER as the current case studies.
-   [ ] Remove or correctly classify out-of-scope Lōʻihi references.
-   [ ] Remove tracked cache files.
-   [ ] Audit requirements and environment.
-   [ ] Create experiment registry.
-   [ ] Create master research strategy.
-   [ ] Update README to distinguish implemented, verified and planned
    work.

**Exit gate:** One authoritative description of the project and a clean
repository.

### Phase 1 --- Paper 1 reproducibility

-   [ ] Re-run raw-data ingestion.
-   [ ] Regenerate ANS and NER feature datasets.
-   [ ] Re-run baseline models.
-   [ ] Re-run five-block CV.
-   [ ] Re-run 4× degradation.
-   [ ] Run real-data 2× degradation.
-   [ ] Re-run modality dropout and noise.
-   [ ] Re-run late-fusion comparisons.
-   [ ] Re-run cross-region comparisons.
-   [ ] Compare all results with manuscript values.
-   [ ] Document any changed results.

**Exit gate:** All numerical claims in Paper 1 trace to reproducible
result files.

### Phase 2 --- Paper 1 validation and manuscript

-   [ ] Audit block geometry and spatial dependence.
-   [ ] Clarify transfer evaluation.
-   [ ] Build geological reference catalogue.
-   [ ] Reproduce geological matching.
-   [ ] Expand related work.
-   [ ] Improve methods and limitations.
-   [ ] Regenerate final figures and tables.
-   [ ] Run independent manuscript and code review.

**Exit gate:** A defensible Paper 1 submission package.

### Phase 3 --- Shared data feasibility

-   [ ] Define candidate additional regions.
-   [ ] Inventory source datasets.
-   [ ] Calculate overlap and effective resolution.
-   [ ] Review data quality and licensing.
-   [ ] Select regions using pre-defined criteria.
-   [ ] Record go/no-go decisions.

**Exit gate:** Additional regions are selected on evidence, not
convenience.

### Phase 4 --- Paper 2

-   [ ] Freeze threat model.
-   [ ] Implement constrained attacks.
-   [ ] Implement attack controls.
-   [ ] Implement defence comparisons.
-   [ ] Test adaptive attacks.
-   [ ] Evaluate clean-data trade-offs.
-   [ ] Produce reproducible results.
-   [ ] Draft and review manuscript.

**Exit gate:** Attack and defence claims are supported by matched,
reproducible experiments.

### Phase 5 --- Paper 3

-   [ ] Build geological reference catalogue.
-   [ ] Implement anomaly-region extraction.
-   [ ] Implement clustering and sensitivity analysis.
-   [ ] Characterise anomaly structures.
-   [ ] Conduct independent spatial comparisons.
-   [ ] Expand regions only after feasibility approval.
-   [ ] Quantify uncertainty and model disagreement.
-   [ ] Draft and review manuscript.

**Exit gate:** Geological claims are supported by traceable reference
evidence and reproducible spatial analysis.

------------------------------------------------------------------------

# PART VIII --- DEFINITION OF DONE

## 14. Final completion checklist

### Repository

-   [ ] One authoritative research scope.
-   [ ] No tracked cache or accidental local files.
-   [ ] Reproducible software environment.
-   [ ] Automated tests pass.
-   [ ] Experiment registry is current.
-   [ ] README distinguishes verified results from planned work.

### Paper 1

-   [ ] ANS and NER case-study raw-to-result workflows reproduced.
-   [ ] Geographic coverage limits are explicit; no Indian Ocean-wide
    coverage claim is made from the two case studies alone.
-   [ ] Baselines reproduced.
-   [ ] 2× and 4× real-data degradation results available.
-   [ ] Noise and dropout results reproduced.
-   [ ] Late-Fusion results reproduced, including trade-offs.
-   [ ] Spatial validation limitations documented.
-   [ ] Cross-region transfer interpreted correctly.
-   [ ] Geological reference comparisons reproducible.
-   [ ] Manuscript tables and figures generated from result files.
-   [ ] Citations and venue formatting checked.

### Paper 2

-   [ ] Threat model specified.
-   [ ] Attacks implemented with explicit constraints.
-   [ ] Clean and matched controls included.
-   [ ] Adaptive evaluation completed.
-   [ ] Defences evaluated against the stated attacks.
-   [ ] Clean-data trade-offs reported.
-   [ ] Results and configurations reproducible.

### Paper 3

-   [ ] Reference-feature catalogue available.
-   [ ] Anomaly extraction method fixed and tested.
-   [ ] Clustering sensitivity analysed.
-   [ ] Spatial matching quantified.
-   [ ] Geological interpretation separated from statistical
    unusualness.
-   [ ] Coverage and uncertainty communicated.
-   [ ] Expanded regions pass data-feasibility gates.

### Scientific integrity

-   [ ] No fabricated results.
-   [ ] No synthetic test described as real-data evidence.
-   [ ] No anomaly score described as a probability without calibration.
-   [ ] No statistical anomaly described as a confirmed geological
    discovery without independent evidence.
-   [ ] No target-reference agreement described as ground-truth
    accuracy.
-   [ ] Negative results and limitations reported.
-   [ ] All authors approve the final research outputs.

------------------------------------------------------------------------

## 15. Immediate next actions

If work begins now, do these first, in order:

1.  Record the Indian Ocean as the overall geographic scope.
2.  Confirm ANS and NER as the current case studies within that scope.
3.  Create the experiment-status registry.
4.  Remove tracked Python cache files.
5.  Reproduce the current ANS and NER pipelines from documented source
    data.
6.  Run and save the missing real-data 2× degradation experiment.
7.  Audit the cross-region transfer interpretation.
8.  Build the geological reference-feature catalogue.
9.  Update Paper 1 from regenerated results, not from manually copied
    numbers.
10. Create an Indian Ocean candidate-region inventory and assess
    additional areas only after the current baseline is reproducible.

**Core principle:** Preserve what already works, verify what has been
reported, clearly label what is not yet done, and make every new
scientific claim reproducible from code, data and configuration.
