from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.style import inject_css, hero, kpi


inject_css()

hero(
    "Toronto KSI Injury Severity Dashboard",
    "A concise view of injury severity, model performance, road-user patterns, "
    "temporal trends, and spatial concentrations across Toronto."
)

st.subheader("Project Snapshot")

col1, col2, col3, col4 = st.columns(4)

with col1:
    kpi("Person records", "10,834")
    st.caption("2006–2025 (development + holdout)")

with col2:
    kpi("Collisions", "7,460")
    st.caption("One collision can involve several persons")

with col3:
    kpi("Severe (Major/Fatal)", "74.28%")
    st.caption("Development 73.6% · Holdout 80.1%")

with col4:
    kpi("Selected model", "Gradient Boosting")
    st.caption("Chosen on validation average precision")

st.divider()

st.subheader("Study Design")

col1, col2, col3 = st.columns(3)

with col1:
    kpi("Study period", "2006–2025")
    st.caption("2006–2022 development · 2023–2025 holdout")

with col2:
    kpi("Population A", "Known injury level")
    st.caption("Persons with known injury status")

with col3:
    kpi("Decision threshold", "0.440741")
    st.caption("Maximizes recall while precision stays ≥ 80%")

st.info(
    """
    **Population A:** People involved in Toronto KSI collisions with a known injury outcome.

    This is the primary modelling population. Because the dataset is person-level,
    a single collision may contribute multiple records when several people are involved.
    """
)

st.divider()

st.subheader("Severity Over Time")

ROOT = Path(__file__).resolve().parents[2]

@st.cache_data
def load_yearly_trend():
    return pd.read_csv(ROOT / "dashboard/data/yearly_trend.csv")

by_year = load_yearly_trend()

start_year, end_year = st.slider(
    "Years to show",
    min_value=int(by_year["year"].min()),
    max_value=int(by_year["year"].max()),
    value=(
        int(by_year["year"].min()),
        int(by_year["year"].max()),
    ),
)

view = by_year[
    by_year["year"].between(start_year, end_year)
].copy()

fig = go.Figure()

# Confidence interval band
fig.add_trace(
    go.Scatter(
        x=view["year"],
        y=view["ci_upper"],
        mode="lines",
        line={"width": 0},
        hoverinfo="skip",
        showlegend=False,
    )
)

fig.add_trace(
    go.Scatter(
        x=view["year"],
        y=view["ci_lower"],
        mode="lines",
        line={"width": 0},
        fill="tonexty",
        fillcolor="rgba(31, 78, 121, 0.12)",
        hoverinfo="skip",
        name="95% CI",
    )
)

# Annual severe prevalence
fig.add_trace(
    go.Scatter(
        x=view["year"],
        y=view["severe_prevalence"],
        mode="lines+markers",
        line={"color": "#1f4e79", "width": 3},
        marker={"size": 8},
        customdata=view[
            ["person_records", "collisions", "severe_cases"]
        ],
        hovertemplate=(
            "<b>%{x}</b>"
            "<br>Severe prevalence: %{y:.1%}"
            "<br>Person records: %{customdata[0]:,}"
            "<br>Collisions: %{customdata[1]:,}"
            "<br>Severe cases: %{customdata[2]:,}"
            "<extra></extra>"
        ),
        name="Severe prevalence",
    )
)

# Development / holdout boundary
if start_year <= 2022 < end_year:
    fig.add_vline(
        x=2022.5,
        line_dash="dash",
        line_color="grey",
        annotation_text="Holdout →",
        annotation_position="top right",
    )   

fig.update_layout(
    height=400,
    plot_bgcolor="white",
    margin={"l": 10, "r": 10, "t": 30, "b": 10},
    yaxis={
        "tickformat": ".0%",
        "title": "Severe prevalence",
        "gridcolor": "#e5e5e5",
    },
    xaxis={
        "title": None,
        "range": [start_year - 0.5, end_year + 0.5],
        "dtick": 1,
    },
    showlegend=False,
)

st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Annual severe prevalence among Population A person records. "
    "Shaded bands show collision-level 95% bootstrap confidence intervals. "
    "Recent years show higher observed severe prevalence, but the change-over-time "
    "analysis found no statistically clear independent period association after "
    "adjusting for road-user group. The dashed line marks the start of the "
    "independent 2023–2025 holdout period."
)

st.subheader("Research Objective")

st.markdown(
    """
    The project investigates the temporal, environmental, spatial, and
    road-user characteristics associated with fatal or major injuries in
    Toronto KSI collisions and evaluates whether modern machine-learning
    methods improve injury-severity prediction and interpretation.
    """
)

st.info(
    """
    Model development used 2006–2022 data. The 2023–2025 period was retained
    as an independent holdout for final evaluation. Descriptive temporal and
    spatial analyses may use the combined 2006–2025 historical data after the
    model and operating threshold were frozen.
    """
)

st.warning(
    "**Read this first.** Results describe associations, not causation, and "
    "recorded KSI collisions, not per-trip or per-person risk. "
    "The 2026 data are excluded."
)

st.divider()

st.subheader("Explore the Dashboard")

c1, c2, c3 = st.columns(3)

with c1:
    st.page_link("views/model_performance.py", label="Model Performance", icon="📊")
    st.caption("How well the model predicts severity, next to simple baselines.")

with c2:
    st.page_link(
        "views/road_users_feature_importance.py",
        label="Road Users & Importance",
        icon="🚶",
    )
    st.caption("Differences between road users and what drives predictions.")

with c3:
    st.page_link(
        "views/trends_spatial_key_findings.py",
        label="Trends, Spatial & Findings",
        icon="🗺️",
    )
    st.caption("Change over time, where collisions concentrate, and main conclusions.")