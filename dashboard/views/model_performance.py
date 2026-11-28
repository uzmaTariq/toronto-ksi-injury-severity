import streamlit as st
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px

from components.style import inject_css, hero, kpi


inject_css()

hero(
    "Model Performance",
    "Validation performance of the frozen injury-severity model and its selected operating threshold."
)

ROOT = Path(__file__).resolve().parents[2]


@st.cache_data
def load_model_comparison():
    return pd.read_csv(ROOT / "dashboard/data/model_comparison.csv")


model_comparison = load_model_comparison()


# -------------------------
# Selected model performance
# -------------------------

st.subheader("Selected Model Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    kpi("Selected model", "Gradient Boosting")
    st.caption("Chosen by mean-fold average precision")

with col2:
    kpi("Decision threshold", "0.440741")
    st.caption("Selected on pooled development validation")

with col3:
    kpi("Precision", "80.04%")
    st.caption("Share of predicted severe cases that were severe")

with col4:
    kpi("Recall", "94.97%")
    st.caption("Share of severe cases correctly identified")

st.caption(
    "For reference, predicting every validation record as severe gives "
    "about 74.7% precision and 100% recall. At the selected threshold, "
    "precision increases to 80.04% while recall decreases to 94.97%."
)

st.info(
    "Performance shown here is based on pooled out-of-fold development validation "
    "(2014–2022, n = 4,471), unless otherwise stated."
)

st.info(
    """
    **Average Precision (AP)** summarizes model performance across all classification
    thresholds using the precision–recall curve.

    **Precision** is the proportion of predicted severe cases that are actually severe
    at the selected operating threshold of 0.440741.
    """
)

st.divider()


# -------------------------
# Model comparison
# -------------------------

st.subheader("Model Comparison")

model_ap = (
    model_comparison
    .groupby("Model", as_index=False)
    .agg(mean_ap=("AP", "mean"))
    .sort_values("mean_ap", ascending=True)
)

model_ap["mean_ap_pct"] = model_ap["mean_ap"] * 100

baselines = {
    "Majority / prevalence",
    "Road-user only",
}

model_ap["Type"] = np.where(
    model_ap["Model"].isin(baselines),
    "Baseline",
    "Model",
)

fig = px.bar(
    model_ap,
    x="mean_ap_pct",
    y="Model",
    orientation="h",
    text="mean_ap_pct",
    color="Type",
    color_discrete_map={
        "Baseline": "#b8c0cc",
        "Model": "#1f4e79",
    },
    labels={
        "mean_ap_pct": "Mean Average Precision (%)",
        "Model": "",
    },
)

fig.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="outside",
    hovertemplate=(
        "<b>%{y}</b>"
        "<br>Mean AP: %{x:.1f}%"
        "<extra></extra>"
    ),
)

fig.update_layout(
    height=400,
    plot_bgcolor="white",
    legend_title_text="",
    margin={
        "l": 10,
        "r": 60,
        "t": 20,
        "b": 20,
    },
    xaxis={
        "range": [0, 100],
        "gridcolor": "#e5e5e5",
        "title": "Mean Average Precision (%)",
    },
)

st.plotly_chart(
    fig,
    width="stretch",
    config={"displayModeBar": False},
)

st.caption(
    "Grey bars are baselines. Gradient Boosting and Random Forest performed "
    "similarly: GB − RF = +0.18 percentage points in AP "
    "(95% CI −0.23 to +0.55). Gradient Boosting was selected by the "
    "predefined mean-fold average-precision rule. Compared with Logistic "
    "Regression, GB improved AP by about 1.56 percentage points "
    "(95% CI +0.93 to +2.17)."
)

st.divider()


# -------------------------
# Precision-recall operating point
# -------------------------

st.subheader("Precision–Recall Operating Point")

threshold_fig = ROOT / "dashboard/data/threshold_tradeoff.png"

col1, col2, col3 = st.columns([1, 8, 1])

with col2:
    st.image(
        threshold_fig,
        caption=(
            "Precision–recall trade-off used to select the operating threshold. "
            "The chosen threshold of 0.440741 satisfies the predefined 80% precision "
            "floor while retaining high recall."
        ),
        width="stretch",
    )

st.info(
    "At the selected threshold, pooled development validation achieved "
    "80.04% precision and 94.97% recall."
)

st.divider()


# -------------------------
# Confusion matrix
# -------------------------

st.subheader("Confusion Matrix")

confusion_fig = ROOT / "dashboard/data/confusion_matrix_threshold.png"

st.image(
    confusion_fig,
    caption=(
        "Confusion matrix at the selected threshold of 0.440741. "
        "Counts are pooled out-of-fold development validation predictions."
    ),
    width="stretch",
)

st.caption(
    "At the selected threshold, the model identified 3,171 severe cases correctly "
    "(true positives) and missed 168 severe cases (false negatives). "
    "It also classified 791 non-severe cases as severe."
)

st.success(
    "The selected threshold prioritizes identifying severe cases. "
    "This produces very high recall (94.97%) while maintaining the predefined "
    "precision floor of about 80%. The trade-off is that many non-severe cases "
    "are also classified as severe, which is expected for a high-recall operating point."
)

@st.cache_data
def load_holdout_metrics():
    return pd.read_csv(ROOT / "dashboard/data/holdout_metrics.csv")

holdout_metrics = load_holdout_metrics()

st.divider()

st.subheader("Independent Holdout Evaluation")

metric_map = dict(
    zip(
        holdout_metrics["Metric"],
        holdout_metrics["Value"],
    )
)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    kpi(
        "Holdout AP",
        f"{metric_map['Average precision (AP)']:.2%}"
    )
    st.caption("2023–2025 independent holdout")

with col2:
    kpi(
        "Holdout Precision",
        f"{metric_map['Severe-class precision']:.2%}"
    )
    st.caption("Precision for the severe class")

with col3:
    kpi(
        "Holdout Recall",
        f"{metric_map['Severe-class recall']:.2%}"
    )
    st.caption("Recall for the severe class")

with col4:
    kpi(
        "Holdout ROC-AUC",
        f"{metric_map['ROC-AUC']:.3f}"
    )
    st.caption("Discrimination on unseen years")

with col5:
    kpi("Holdout Specificity", "29.61%")
    st.caption("Share of non-severe cases correctly identified")

st.info(
    "The frozen Gradient Boosting model was evaluated on the independent "
    "2023–2025 holdout without re-tuning the model or operating threshold."
)

st.divider()

st.subheader("Holdout Confusion Matrix")

holdout_confusion_fig = ROOT / "dashboard/data/holdout_confusion_matrix.png"


st.image(
    holdout_confusion_fig,
        caption=(
            "Confusion matrix for the frozen Gradient Boosting model on the "
            "independent 2023–2025 holdout period."
        ),
        width="stretch",
)

st.caption(
    "On the independent 2023–2025 holdout, the model correctly identified "
    "900 severe cases and missed 35 severe cases. It also classified "
    "164 non-severe cases as severe."
)

st.success(
    "On the independent 2023–2025 holdout, the frozen model achieved "
    "84.59% precision and 96.26% recall. Compared with the all-severe "
    "baseline precision of 80.05%, this is a gain of about 4.54 percentage "
    "points in precision, while missing 3.74% of severe cases."
)