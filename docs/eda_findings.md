# Phase 3 — Exploratory Data Analysis and Statistical Analysis Findings

## 1. Purpose and scope

Phase 3 examined the Toronto KSI development-period data to understand the injury-severity target, quantify the population-selection artifact, identify data-quality and encoding concerns, estimate exploratory associations, and prepare a handoff for Phase 4 modelling.

Only prepared development-period files were used:

- `development_primary.csv`
- `development_appendix.csv`
- `development_blank_nonsevere.csv`

The raw KSI dataset, `model_population.csv`, holdout data, and 2026 exploratory data were not loaded. The primary development file contained 9,666 person records, 6,575 collisions, 32 predictors, and the metadata fields `severe`, `collision_id`, and `year`. Development years ranged from 2006 through 2022.

The random seed was set to 42.

## 2. Population-selection artifact

Three development populations were compared.

| Population | Persons | Collisions | Severe persons | Non-severe persons | Severe prevalence |
|---|---:|---:|---:|---:|---:|
| A — Known injury | 9,666 | 6,575 | 7,113 | 2,553 | 73.59% |
| B — Multi-person only | 4,842 | 1,751 | 2,289 | 2,553 | 47.27% |
| C — Blank as non-severe | 16,159 | 6,575 | 7,113 | 9,046 | 44.02% |

Population A contains 4,824 single-person collisions. These records are severe by construction because the Toronto KSI dataset contains collisions with at least one killed or seriously injured person, while the known-injury population excludes records without a recorded injury outcome.

Consequently, every retained person in a single-person collision is severe. This creates a strong selection artifact and inflates the severe prevalence of Population A.

Population B removes single-person collisions and is used only as a diagnostic population. It is not automatically recommended as the final modelling population because it excludes most collisions and changes the research population.

Population C retains all development-period person records and provisionally treats blank injury values as non-severe. It remains a sensitivity population because the semantic meaning of blank injury has not been authoritatively established.

## 3. Collision-size diagnostic

The number of retained persons per collision was evaluated as a diagnostic indicator of population construction. It is not proposed as a primary model predictor.

Diagnostic AUC values were:

- Population A: 0.881
- Population B: 0.629
- Population C: 0.645

The high value in Population A demonstrates that collision composition strongly predicts whether a retained person is labelled severe. The reduced AUC values in Populations B and C show that the relationship is substantially weakened after removing structurally severe single-person collisions or retaining blank injury records as non-severe.

These findings quantify a dataset-selection mechanism and must not be interpreted causally.

## 4. Road-user sensitivity across populations

Severe proportions differed substantially across population definitions.

| Road user | Known injury | Multi-person only | Blank as non-severe |
|---|---:|---:|---:|
| Driver | 56.8% | 41.8% | 20.8% |
| Passenger | 47.4% | 42.8% | 31.5% |
| Pedestrian | 95.0% | 71.2% | 94.1% |
| Motorcyclist | 95.5% | 81.0% | 92.5% |
| Cyclist | 98.1% | 73.2% | 96.0% |
| Overall | 73.59% | 47.27% | 44.02% |

The largest population sensitivity occurred for drivers and passengers. The known-injury definition excludes many blank injury records for these groups, producing much higher severe proportions than Population C.

Pedestrians, motorcyclists, and cyclists retained high severe proportions under Population C, but their proportions decreased in the multi-person-only diagnostic population.

These comparisons are descriptive. They do not establish causal road-user effects.

## 5. Target distribution and uncertainty

For the known-injury population, severe prevalence increased slightly across the predefined time windows:

- 2014–2016: 73.26%
- 2017–2019: 74.73%
- 2020–2022: 76.55%

Collision-level bootstrap confidence intervals used 2,000 resamples and seed 42:

| Population | Severe prevalence | 95% bootstrap interval |
|---|---:|---:|
| A — Known injury | 73.59% | 72.50%–74.70% |
| B — Multi-person only | 47.27% | 46.03%–48.57% |
| C — Blank as non-severe | 44.02% | 43.48%–44.54% |

Whole collisions, rather than individual person records, were resampled to preserve within-collision dependence.

The non-severe counts in Population A were:

- Driver: 1,372
- Passenger: 975
- Pedestrian: 157
- Motorcyclist: 34
- Cyclist: 15

Drivers and passengers support the strongest inferential analyses. Pedestrian findings require exploratory interpretation, while motorcyclist and cyclist results require primarily descriptive interpretation because of limited non-severe information.

These roles must be reconsidered if the primary population changes.

## 6. Missingness and data quality

The modelling feature preparation function was applied to the EDA analysis copy so that structural missingness followed the same rules intended for modelling.

The categories `Not Applicable`, `Missing`, and `Not Recorded` were retained as distinct concepts. After structural preparation, 391 remaining categorical missing values in Population A were represented explicitly as `Missing`.

Categorical and Boolean predictors contained no remaining unrepresented missing values. Numerical missingness was retained for reporting and later pipeline imputation, including missing values in age and isolated missing coordinates.

High raw missingness in pedestrian-, cyclist-, and vehicle-specific variables largely reflected structural applicability. These predictors must therefore be analyzed only in their appropriate road-user populations.

Every categorical summary was checked to ensure that its counts summed to the corresponding population or stratum size.

## 7. Sparse and unusual values

A categorical level was flagged as sparse when it contained fewer than 30 development rows and/or fewer than 30 collisions.

For inferential analysis copies, levels with fewer than 30 rows were eligible for pooling into `Other (rare)`. This pooling was used for exploratory statistical stability and does not automatically determine the Phase 4 modelling encoding.

Levels with at least 50 rows and a severe proportion of either 0% or 100% were flagged as near-perfect associations.

Additional checks covered:

- age value 99 as a possible top-code
- latitude and longitude ranges
- hour distribution
- records occurring at hour 0
- categorical cardinality
- effective collision counts
- implausible and unusual values

Approximately 3.5% of the current records occurred at hour 0. This value was retained as a valid hour category and was not automatically treated as missing.

## 8. Applicability decisions

Road-user-specific variables were not tested across structural `Not Applicable` categories.

The frozen applicability rules included:

- `pedact`, `pedcond`, and `pedtype`: pedestrians only
- `cyclistype`, `cycact`, and `cyccond`: cyclists only
- `vehtype`, `manoeuvre`, and `initdir`: applicable road-user populations only

Cyclist-specific variables remain descriptive because the cyclist stratum contains too little non-severe information for stable inference.

Structural `Not Applicable` categories were created through road-user rules. Their association with `road_user` is therefore an encoding consequence and not a substantive empirical finding.

## 9. GEE and FDR analysis

Exploratory predictor tests used logistic generalized estimating equations with:

- exchangeable working correlation
- robust standard errors
- `collision_id` as the grouping variable
- one predictor at a time
- road-user adjustment where appropriate

The analysis did not fit all predictors jointly.

There were 26 pre-specified candidate predictor-level tests. Following the estimability review:

- 23 predictors had valid tests
- 3 predictors were labelled `Not tested`
- 19 tests were significant after Benjamini–Hochberg adjustment at q = 0.05

The predictors excluded after the estimability review were:

- `vehtype`
- `manoeuvre`
- `pedtype`

These predictors were retained for descriptive analysis. No p-value was imputed or substituted for an unestimable test.

Five of the 48 attempted GEE specifications did not converge. The final FDR family used one valid pre-specified test per eligible predictor and excluded invalid or descriptive-only tests.

Scientific notation such as `1.42e-07` represents a very small p-value and is a standard numerical display format.

The inferential results describe exploratory associations only. They are not causal effects and must not be used as automatic feature-selection rules.

## 10. Effect sizes and predictor relationships

Coefficient-level GEE results, robust standard errors, odds ratios, confidence intervals, and p-values were saved for estimable specifications.

Bias-corrected Cramér’s V was used to examine categorical predictor relationships. Spearman correlation was used where appropriate for numerical predictors.

The relationship analysis identified expected redundancy involving:

- road-user involvement flags and `road_user`
- road-user-specific `Not Applicable` categories
- neighbourhood, ward, and police division variables

Neighbourhoods, wards, and divisions did not show perfect nesting in the prepared records. Spatial variables may therefore encode overlapping but non-identical geographic information.

EDA results should inform encoding, regularization, interaction hypotheses, and stability checks rather than remove predictors solely because of p-values or univariate effect sizes.

## 11. Temporal and spatial analysis

Hour, month, and day of week were treated as categorical variables. Year was retained only as split and comparison metadata.

Spatial analysis used collision-level records for maps and area counts. Latitude, longitude, and neighbourhood were not evaluated using single-variable AUC or GEE.

Area-level findings require at least 30 collisions before interpretation.

Spatial outputs use the term **KSI collision concentration**, with the caption:

> KSI collisions only; not a measure of per-trip or population risk.

The spatial results do not identify “dangerous areas” and do not estimate population or exposure-adjusted risk.

## 12. Appendix variables

Appendix variables were loaded only from `development_appendix.csv` and remained separate from the primary predictor analysis.

Their interpretation depends on D-024, the prediction-stage availability rule. In particular, `per_inv` and `safequip` remain sensitivity-only unless a later documented decision establishes that they are available at the intended prediction stage.

The appendix file was not substituted with `model_population.csv`.

## 13. Comparison with the earlier study

The earlier study’s text-reported counts imply approximately 46.4% severe injury, not 53.6%.

The earlier study also excluded passengers. Its population is not directly comparable with the current known-injury population because:

- the earlier study included its reported `None` injury category
- the current known-injury population excludes blank injury rows
- the earlier study excluded passengers
- the current project includes passengers
- predictor definitions and evaluation methods differ

All comparisons with the earlier study are therefore labelled **not like-for-like** unless a compatible comparison subset is constructed.

## 14. Blank-injury interpretation

The current analysis does not establish whether blank injury means:

- no injury
- unknown injury
- not applicable
- not recorded

Authoritative Toronto documentation, metadata, supervisor guidance, or data-steward clarification is still required.

Population C must not be treated as the final primary population solely because its prevalence is closer to the earlier study. Similarly, Population A must not be interpreted as estimating general injury risk.

## 15. Population decision rule

The target decision deadline is November 5, 2026.

The population review should consider:

- semantic validity of the target
- consistency with the research question
- severity of the selection artifact
- target interpretability
- comparability with earlier research
- sample size
- collision coverage
- subgroup stability
- modelling feasibility

If authoritative clarification is unavailable, the proposed default rule is:

- retain the known-injury population only as a clearly caveated primary analysis if its target definition is considered defensible
- retain blank-as-non-severe as a co-equal sensitivity analysis
- retain multi-person-only as a diagnostic analysis
- do not interpret the known-injury model as estimating general injury risk

This default remains proposed rather than finalized until it is formally recorded in the project decision log.

## 16. Phase 4 modelling handoff

The modelling handoff contains one row for each of the 32 primary predictors. It records predictor type, unit of analysis, missingness, cardinality, sparse levels, applicability, inferential status, FDR status, prediction-stage concerns, and encoding options.

Phase 4 should examine:

- rare-category pooling alternatives
- explicit missingness encodings
- nonlinear age relationships
- categorical temporal encoding
- spatial encoding and redundancy
- road-user interactions
- collision-aware validation
- subgroup stability across population definitions

EDA results must not be used as automatic feature selection. Model comparison and predictor selection belong in Phase 4.

## 17. Unresolved decisions and Phase 4 gate

The final modelling population remains under review. Consequently, Phase 3 does not finalize:

- the primary modelling population
- the universal severe-prevalence baseline
- the PR-AUC baseline
- the majority-class baseline
- `P_min`
- the operating threshold
- the final model-freeze configuration
- the final FDR family for a different population

Existing population-related decisions D-003, D-004, D-006, and D-021 remain under review. New decision-log entries document the blank-injury interpretation, final population selection, default population rule, revised prevalence, revised baselines, revised `P_min`, revised FDR family, and prior-study comparability.

If the primary population changes, the applicability assessment and FDR test family must be regenerated and frozen again before Phase 4 modelling.