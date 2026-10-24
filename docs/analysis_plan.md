# Analysis Plan

## Project Objective

The project will develop a post-crash injury-severity classification model for Toronto KSI collision records.

The modelling task is to predict whether an involved person experiences a severe injury using information available from the collision record without using variables that directly encode the final injury outcome.

## Target Definition

The binary target is defined as:

- `1` = Severe injury (`Major` or `Fatal`)
- `0` = Non-severe injury (`Minimal` or `Minor`)

Records with missing `injury` values are excluded from the primary modelling population.

## Primary Modelling Population

The primary modelling population includes records with known `injury` outcomes and excludes `owner` and `other` road-user records.

The final modelling population contains **11,070 records**.

Temporal partitions are:

- **Development:** 2006–2022
- **Final holdout:** 2023–2025
- **Exploratory partial-year check:** 2026

The development partition contains **9,666 records across 6,575 collisions**, with **73.59% severe outcomes**.

The final holdout contains **1,168 records across 885 collisions**, with **80.05% severe outcomes**.

The 2026 exploratory partition contains **236 records across 160 collisions**, with **73.73% severe outcomes**.

All records belonging to the same `collision_id` must remain within the same partition.

## Temporal Validation Strategy

The 2023–2025 period is fixed as the final temporal holdout.

The holdout was selected using temporal coverage, class counts, and subgroup sample sizes rather than model performance.

The holdout will remain untouched during:

- preprocessing
- imputation
- feature engineering
- feature selection
- resampling
- model tuning
- threshold selection
- model comparison

The 2026 data are incomplete and will be used only as an exploratory partial-year check.

## Predictor Exclusions

The following variables will not be used as modelling predictors:

- `_id`
- `collision_id`
- `veh_no`
- `per_no`
- `injury`
- `acclass`
- `fatal_no`
- `geometry`
- `stname1`
- `stname2`
- `stname3`

`collision_id` will be retained outside the feature matrix for grouped splitting and record tracing.

`acclass` and `fatal_no` are excluded because they contain outcome-related information and would introduce target leakage.

Detailed location identifiers are excluded from primary modelling because of their high cardinality and risk of overfitting.

## Temporal Features

`year` will be used only for temporal splitting and period comparisons and will not be used as a modelling predictor.

Potential engineered temporal predictors include:

- month
- weekday
- hour

These will be derived from `accdate` during feature engineering.

## Candidate Predictors

Candidate predictors include collision context, person and vehicle characteristics, road-user characteristics, behaviour-related variables, and selected spatial variables.

A limited spatial representation will be used to reduce redundancy among variables such as:

- longitude
- latitude
- neighbourhood
- wardname
- division

## Variables Requiring Sensitivity Review

The following variables require additional review before final inclusion:

- `safequip`
- `per_inv`

Sensitivity analysis will compare models with and without these variables.

The derived binary indicator variables will be retained provisionally and their definitions will be verified before final modelling.

## Missing-Data Strategy

Missingness differs substantially across variables and road-user groups.

Road-user-specific fields contain structural missingness where variables are not applicable to certain road-user types. These values should not automatically be imputed using overall means, medians, or modes.

`accloc` shows a strong temporal missingness pattern, particularly in earlier years, and will be handled separately from road-user-specific structural missingness.

All imputation and preprocessing decisions will be fitted using development data only and then applied unchanged to the final holdout.

## Sensitivity Analyses

Sensitivity analyses will include:

- models with and without `safequip`
- models with and without `per_inv`
- performance across major road-user subgroups
- a secondary model restricted to `driver` and `passenger` records
- comparison with an alternative population in which blank `injury` values are treated as non-severe while still excluding `owner` and `other` records

The alternative population contains approximately **18,667 records**, with approximately **44.05% severe outcomes**.

This alternative will be treated only as a sensitivity analysis because the audit did not establish that all blank `injury` values represent non-severe or uninjured persons.

Sensitivity results will be reported separately and will not be used to redefine the final temporal holdout.