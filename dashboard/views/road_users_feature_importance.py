import streamlit as st
from pathlib import Path

import pandas as pd
import plotly.express as px

from components.style import inject_css, hero


inject_css()

hero(
    "Road Users & Feature Importance",
    "Road-user subgroup performance and the predictors that contributed most "
    "to the frozen injury-severity model."
)

ROOT = Path(__file__).resolve().parents[2]


@st.cache_data
def load_road_user_metrics():
    return pd.read_csv(
        ROOT / "dashboard/data/road_user_threshold_metrics.csv"
    )


road_user_metrics = load_road_user_metrics()


# -------------------------
# Prepare road-user metrics
# -------------------------

road_user_metrics.columns = [
    col.strip().lower().replace(" ", "_").replace("-", "_")
    for col in road_user_metrics.columns
]

road_user_col = next(
    col for col in road_user_metrics.columns
    if "road" in col and "user" in col
)

prevalence_col = next(
    col for col in road_user_metrics.columns
    if "prevalence" in col
)

precision_col = next(
    col for col in road_user_metrics.columns
    if "precision" in col
)

recall_col = next(
    col for col in road_user_metrics.columns
    if "recall" in col
)

roc_auc_col = next(
    col for col in road_user_metrics.columns
    if "roc" in col and "auc" in col
)


# -------------------------
# Road-user performance
# -------------------------

st.subheader("Road-User Performance")

st.info(
    "Subgroup metrics are based on pooled out-of-fold development validation "
    "(2014–2022) at the selected threshold of 0.440741. These are not holdout "
    "subgroup results. For pedestrians, cyclists, and motorcyclists, severe "
    "prevalence is already extremely high and recall is approximately 100%. "
    "As a result, precision is close to the prevalence baseline, so these high "
    "values should not be interpreted as strong within-group model skill. "
    "Drivers and passengers provide more informative subgroup discrimination."
)

sample_sizes = {
    "driver": 1377,
    "passenger": 817,
    "pedestrian": 1461,
    "cyclist": 373,
    "motorcyclist": 443,
}

road_user_metrics["Person records"] = (
    road_user_metrics[road_user_col]
    .str.lower()
    .map(sample_sizes)
)

display_table = road_user_metrics[
    [
        road_user_col,
        "Person records",
        prevalence_col,
        precision_col,
        recall_col,
        roc_auc_col,
    ]
].copy()

display_table[prevalence_col] *= 100
display_table[precision_col] *= 100
display_table[recall_col] *= 100

display_table["Precision gain over prevalence (pp)"] = (
    (display_table[precision_col] - display_table[prevalence_col]).round(1) + 0.0
)

display_table = display_table.rename(
    columns={
        road_user_col: "Road user",
        prevalence_col: "Severe prevalence (%)",
        precision_col: "Precision (%)",
        recall_col: "Recall (%)",
        roc_auc_col: "ROC-AUC",
    }
)

st.dataframe(
    display_table.style.format(
        {
            "Person records": "{:,.0f}",
            "Severe prevalence (%)": "{:.1f}",
            "Precision (%)": "{:.1f}",
            "Recall (%)": "{:.1f}",
            "ROC-AUC": "{:.3f}",
            "Precision gain over prevalence (pp)": "{:+.1f}",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.divider()


# -------------------------
# Road-user comparison chart
# -------------------------

st.subheader("Prevalence, Precision and Recall by Road User")

road_user_chart = road_user_metrics[
    [
        road_user_col,
        prevalence_col,
        precision_col,
        recall_col,
    ]
].copy()

for col in (
    prevalence_col,
    precision_col,
    recall_col,
):
    road_user_chart[col] *= 100

road_user_long = road_user_chart.melt(
    id_vars=road_user_col,
    value_vars=[
        prevalence_col,
        precision_col,
        recall_col,
    ],
    var_name="Metric",
    value_name="Percent",
)

road_user_long["Metric"] = road_user_long["Metric"].replace(
    {
        prevalence_col: "Severe prevalence",
        precision_col: "Precision",
        recall_col: "Recall",
    }
)

fig = px.bar(
    road_user_long,
    x=road_user_col,
    y="Percent",
    color="Metric",
    barmode="group",
    labels={
        road_user_col: "Road user",
        "Percent": "Percent (%)",
    },
    color_discrete_map={
        "Severe prevalence": "#b8c0cc",
        "Precision": "#1f4e79",
        "Recall": "#7da0c4",
    },
    category_orders={
        "Metric": [
            "Severe prevalence",
            "Precision",
            "Recall",
        ]
    },
)

fig.update_layout(
    height=430,
    plot_bgcolor="white",
    legend_title_text="",
    yaxis={
        "range": [0, 105],
        "gridcolor": "#e5e5e5",
        "title": "Percent (%)",
    },
    xaxis={
        "title": None,
    },
    margin={
        "l": 10,
        "r": 10,
        "t": 20,
        "b": 20,
    },
)

fig.update_traces(
    hovertemplate=(
        "<b>%{x}</b>"
        "<br>%{fullData.name}: %{y:.1f}%"
        "<extra></extra>"
    )
)

st.plotly_chart(
    fig,
    width="stretch",
    config={"displayModeBar": False},
)

st.caption(
    "For pedestrians, cyclists, and motorcyclists, precision is very close to "
    "the underlying severe prevalence and recall is approximately 100%, so the "
    "model provides little or essentially no precision gain over an all-severe "
    "rule within those groups. The gain is more meaningful for drivers "
    "(about +4.8 pp) and passengers (about +7.0 pp)."
)

st.divider()


# -------------------------
# Feature importance
# -------------------------

st.subheader("Top Five Predictors")

feature_importance = pd.DataFrame(
    {
        "Predictor": [
            "Road user",
            "Impact type",
            "Involved person age",
            "Vehicle manoeuvre",
            "Initial direction",
        ],
        "AP decrease (pp)": [
            12.62,
            1.05,
            0.68,
            0.46,
            0.44,
        ],
    }
)

feature_importance = feature_importance.sort_values(
    "AP decrease (pp)",
    ascending=True,
)

fig = px.bar(
    feature_importance,
    x="AP decrease (pp)",
    y="Predictor",
    orientation="h",
    text="AP decrease (pp)",
    labels={
        "AP decrease (pp)": (
            "Decrease in Average Precision "
            "(percentage points)"
        ),
        "Predictor": "",
    },
)

fig.update_traces(
    marker_color="#1f4e79",
    texttemplate="%{text:.2f} pp",
    textposition="outside",
    hovertemplate=(
        "<b>%{y}</b>"
        "<br>AP decrease: %{x:.2f} percentage points"
        "<extra></extra>"
    ),
)

fig.update_layout(
    height=400,
    plot_bgcolor="white",
    showlegend=False,
    margin={
        "l": 10,
        "r": 80,
        "t": 20,
        "b": 20,
    },
    xaxis={
        "title": (
            "Decrease in Average Precision "
            "(percentage points)"
        ),
        "gridcolor": "#e5e5e5",
    },
)

st.plotly_chart(
    fig,
    width="stretch",
    config={"displayModeBar": False},
)

st.caption(
    "Permutation importance measures how much validation average precision "
    "decreases when a predictor is disrupted. Road-user type was by far the "
    "strongest predictive contributor."
)

st.warning(
    "Feature importance is predictive, not causal. A high importance value "
    "does not mean that changing that characteristic would directly cause "
    "injury severity to change."
)

st.divider()


# -------------------------
# Key interpretation
# -------------------------

st.subheader("Key Interpretation")

st.success(
    "Road-user type is the dominant predictor, reflecting large differences "
    "in severe-injury prevalence across road-user groups. Within pedestrians, "
    "cyclists, and motorcyclists, however, the model provides little additional "
    "precision beyond the already high prevalence baseline. Subgroup performance "
    "should therefore always be interpreted relative to each group's severe rate."
)