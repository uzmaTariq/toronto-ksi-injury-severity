# Toronto KSI Injury Severity

Machine learning and statistical analysis of Toronto KSI collision data to examine factors associated with fatal or major injury outcomes and to evaluate whether modern predictive models improve injury-severity prediction.

This repository contains the code, notebooks, outputs, figures, and Streamlit dashboard for the DAMO 699 capstone project.

## Project Highlights

- Audited 20,771 person-level collision records and identified 46.69% missing injury outcomes.
- Compared Logistic Regression, Random Forest and Gradient Boosting using forward-chaining temporal validation.
- Achieved 96.26% recall, 84.59% precision and 0.861 ROC-AUC for severe-injury prediction on an independent temporal holdout dataset.
- Identified 123 recurring collision locations through geospatial analysis.
- Developed an interactive Streamlit dashboard presenting model performance, temporal trends and spatial patterns.
- Implemented reproducible analytical workflows using Python and GitHub.

## Project Objective

The project investigates:

> What temporal, environmental, spatial, road-user, and collision characteristics are associated with fatal or major injuries in Toronto KSI collisions, and can modern machine-learning methods improve prediction and interpretation compared with earlier work?

The analysis is predictive and descriptive. It does not make causal claims.

## Data and Population

The project uses Toronto Police Service KSI collision data.

Primary modelling population:

- **Population A — persons with known injury level**
- Development period: **2006–2022**
- Independent holdout period: **2023–2025**
- Exploratory 2026 data are kept separate from model development and evaluation.

Development data:

- **9,666 person records**
- **6,575 unique collisions**
- Severe-injury prevalence: approximately **73.6%**

The combined 2006–2025 development and holdout data contain:

- **10,834 person records**
- **7,460 unique collisions**
- Severe-injury prevalence: approximately **74.3%**

## Target

The binary target is:

- `1` = fatal or major injury
- `0` = non-severe injury

The positive class is severe injury.

## Modelling Approach

Three machine-learning models were compared:

- Logistic Regression
- Random Forest
- Gradient Boosting

Two reference baselines were also included:

- Majority / prevalence baseline
- Road-user-only baseline

Model selection used three forward-chaining temporal validation folds:

1. Train 2006–2013, validate 2014–2016
2. Train 2006–2016, validate 2017–2019
3. Train 2006–2019, validate 2020–2022

The final model was selected using the predefined rule of highest equally weighted mean-fold average precision.

## Final Model

The selected model is:

**Gradient Boosting**

Selected operating threshold:

**0.440741**

The threshold was chosen on pooled development validation using a predefined precision floor of 80%.

Pooled development validation performance:

- Precision: **80.04%**
- Recall: **94.97%**
- Validation records: **4,471**

Gradient Boosting and Random Forest performed similarly:

- GB − RF average-precision difference: **+0.18 percentage points**
- 95% CI: **−0.23 to +0.55**

Gradient Boosting showed a clearer improvement over Logistic Regression:

- GB − LR average-precision difference: **+1.56 percentage points**
- 95% CI: **+0.93 to +2.17**

## Independent Holdout Evaluation

The frozen Gradient Boosting model and selected threshold were evaluated on the independent 2023–2025 holdout without re-tuning.

Holdout performance:

- Average Precision: **95.68%**
- Precision: **84.59%**
- Recall: **96.26%**
- ROC-AUC: **0.861**

Holdout severe prevalence was approximately **80.05%**.

## Road-User Findings

Road-user type was the strongest predictor in permutation-importance analysis.

Top predictors by decrease in validation average precision:

- Road user: **12.62 percentage points**
- Impact type: **1.05**
- Involved person age: **0.68**
- Vehicle manoeuvre: **0.46**
- Initial direction: **0.44**

Feature importance is predictive, not causal.

Pedestrians, cyclists, and motorcyclists had extremely high severe-injury prevalence. Their high precision and recall therefore need to be interpreted relative to the prevalence baseline rather than as evidence of strong within-group discrimination.

## Population Diagnostic

Population A includes a single-retained-person subgroup in which all retained records are severe.

Because this can make pooled performance appear stronger, a multi-person collision population was used as a diagnostic sensitivity analysis.

This diagnostic population is not the primary modelling population because using it as the main sample would exclude genuine KSI collisions with only one retained injured person.

## Temporal Analysis

The project also examined changes over time from 2006–2025.

Key findings include:

- Recorded KSI collisions declined from **481 in 2006** to **255 in 2025**.
- The vulnerable-road-user share increased over time.
- Observed severe-injury prevalence increased in recent years.
- After standardizing for road-user composition, the increase was much smaller.
- Adjusted analysis found no statistically clear independent period association after accounting for road-user group.

These results are descriptive rather than causal.

## Spatial Analysis

Spatial analysis examined:

- neighbourhood collision concentration
- repeated collision locations
- pedestrian, cyclist, and motorcyclist collision distributions
- collision-level geographic patterns

West Humber–Clairville had the highest recorded number of unique KSI collisions in the neighbourhood summary.

Spatial counts should not be interpreted as location-specific risk because traffic exposure, population, road-network length, pedestrian activity, and cycling activity are not standardized.

## Dashboard

The repository includes an interactive Streamlit dashboard with four main views:

1. Overview
2. Model Performance
3. Road Users & Feature Importance
4. Trends, Spatial Analysis & Key Findings

The dashboard includes:

- project KPIs
- validation and holdout model performance
- model comparison
- road-user subgroup analysis
- feature importance
- temporal trends
- neighbourhood collision concentration
- repeat-location hotspots
- an interactive collision-level map
- key findings and road-safety implications

Dashboard-specific data and figures are stored in:

```text
dashboard/data/
```

## Running the Dashboard

From the repository root:

```powershell
streamlit run dashboard/app.py
```

Then open the local Streamlit URL shown in the terminal.

## Environment

The project uses Python 3.12.

Install dependencies with:

```powershell
pip install -r requirements.txt
```

Key dashboard dependencies include:

- Streamlit
- pandas
- NumPy
- Plotly

## Repository Structure

```text
dashboard/
    app.py
    components/
    data/
    views/

data/

docs/

models/

notebooks/
    01_data_audit.ipynb
    02_data_preparation.ipynb
    03_eda_statistical_analysis.ipynb
    04_modelling.ipynb
    04b_feature_importance.ipynb
    05_final_evaluation.ipynb
    06_change_over_time.ipynb
    07_sensitivity_analysis.ipynb
    08_prior_study_comparison.ipynb
    09_spatial_analysis.ipynb

outputs/
    figures/
    tables/

reports/

src/

tests/
```

## Reproducibility

The final modelling configuration was frozen after model selection.

Reproducibility checks confirmed that the frozen model rebuild reproduced the development predictions and classifications for all development records.

The model, predictor list, selected threshold, random seed, software versions, and other configuration details are preserved in the project configuration files.

## Important Limitations

- The dataset contains recorded KSI collisions rather than all traffic events.
- Spatial results are not exposure-adjusted.
- Severe prevalence differs strongly between road-user groups.
- Population-selection effects influence some pooled performance measures.
- Model associations and feature importance do not establish causation.
- Results should support further road-safety investigation rather than be interpreted as causal estimates of individual or location-specific risk.

## Capstone Project

DAMO 699 — Capstone Project  
Master of Data Analytics  
University of Niagara Falls Canada
