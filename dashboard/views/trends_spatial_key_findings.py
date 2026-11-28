import streamlit as st
from pathlib import Path

import pandas as pd
import plotly.express as px

from components.style import inject_css, hero


# -------------------------------------------------
# Page setup
# -------------------------------------------------

inject_css()

hero(
    "Trends, Spatial Analysis & Key Findings",
    "How recorded Toronto KSI collisions changed over time, where they were "
    "concentrated, and what the combined analyses suggest for road-safety investigation."
)

ROOT = Path(__file__).resolve().parents[2]


# -------------------------------------------------
# Load dashboard data
# -------------------------------------------------

@st.cache_data
def load_yearly_trend():
    return pd.read_csv(
        ROOT / "dashboard/data/yearly_trend.csv"
    )


@st.cache_data
def load_neighbourhood_counts():
    return pd.read_csv(
        ROOT / "dashboard/data/09_neighbourhood_collision_counts.csv"
    )


@st.cache_data
def load_repeat_locations():
    return pd.read_csv(
        ROOT / "dashboard/data/09_repeat_locations.csv"
    )


@st.cache_data
def load_spatial_collisions():
    return pd.read_csv(
        ROOT / "dashboard/data/collision_spatial_dashboard.csv"
    )


yearly_trend = load_yearly_trend()
neighbourhood_counts = load_neighbourhood_counts()
repeat_locations = load_repeat_locations()
spatial_df = load_spatial_collisions()


# -------------------------------------------------
# Tabs
# -------------------------------------------------

tab_trends, tab_spatial, tab_findings = st.tabs(
    [
        "Temporal Trends",
        "Spatial Patterns",
        "Key Findings",
    ]
)


# =================================================
# TAB 1 — TEMPORAL TRENDS
# =================================================

with tab_trends:

    st.subheader("Temporal Trends")

    st.info(
        "Temporal results are descriptive. Changes in observed severe prevalence "
        "should be interpreted alongside changes in road-user composition rather "
        "than as evidence of a causal time effect."
    )

    # ---------------------------------------------
    # Annual collision volume
    # ---------------------------------------------

    st.subheader("Annual KSI Collision Volume")

    collision_volume_fig = (
        ROOT / "dashboard/data/yearly_collision_volume.png"
    )

    st.image(
        collision_volume_fig,
        caption=(
            "Recorded KSI collision volume across 2006–2025. "
            "The COVID-19 period is highlighted, and the dashed line separates "
            "development years from the independent holdout period."
        ),
        width="stretch",
    )

    first_year_row = yearly_trend.loc[
        yearly_trend["year"].idxmin()
    ]

    last_year_row = yearly_trend.loc[
        yearly_trend["year"].idxmax()
    ]

    st.caption(
        f"Unique recorded KSI collisions declined from "
        f"{int(first_year_row['collisions']):,} in "
        f"{int(first_year_row['year'])} to "
        f"{int(last_year_row['collisions']):,} in "
        f"{int(last_year_row['year'])}."
    )

    st.divider()

    # ---------------------------------------------
    # Road-user composition
    # ---------------------------------------------

    st.subheader("Road-User Composition Over Time")

    road_user_composition_fig = (
        ROOT / "dashboard/data/yearly_road_user_composition.png"
    )

    st.image(
        road_user_composition_fig,
        caption=(
            "Annual composition of the five main road-user groups. "
            "VRU = pedestrians, cyclists, and motorcyclists."
        ),
        width="stretch",
    )

    st.caption(
        "The share of vulnerable road users increased over time, from about "
        "42% in 2006 to about 56% in 2025. This shift occurred largely because "
        "vehicle-occupant records declined faster than vulnerable-road-user records."
    )

    st.divider()

    # ---------------------------------------------
    # Composition-standardized prevalence
    # ---------------------------------------------

    st.subheader(
        "Observed vs Composition-Standardized Prevalence"
    )

    st.info(
        """
        **Composition standardization** estimates what severe-injury prevalence would look like
        if the mix of road-user groups had remained the same over time.

        This helps separate changes in severity from changes in who was involved in KSI collisions.
        """
    )

    prevalence_group_fig = (
        ROOT / "dashboard/data/yearly_prevalence_by_group.png"
    )

    st.image(
        prevalence_group_fig,
        caption=(
            "Observed severe prevalence compared with prevalence standardized "
            "to the 2006–2016 road-user composition."
        ),
        width="stretch",
    )

    st.caption(
        "Observed severe prevalence rose in recent years, while the "
        "composition-standardized series changed much less. This supports the "
        "interpretation that changing road-user composition explains an important "
        "part of the recent increase in observed severe prevalence."
    )

    st.success(
        "The temporal analysis suggests that the higher severe-injury prevalence "
        "observed in recent years is strongly associated with changes in road-user "
        "composition. After adjustment for road-user group, there was no "
        "statistically clear independent period effect."
    )


# =================================================
# TAB 2 — SPATIAL PATTERNS
# =================================================

with tab_spatial:

    st.subheader("Spatial Analysis")

    st.info(
        "Spatial results describe where recorded KSI collisions were concentrated. "
        "They are counts and density patterns, not direct measures of "
        "location-specific risk, because traffic exposure, population, road-network "
        "length, pedestrian activity, and cycling activity are not standardized."
    )

    # ---------------------------------------------
    # Neighbourhood concentration
    # ---------------------------------------------

    st.subheader("Neighbourhood Concentration")

    top_neighbourhoods = (
        neighbourhood_counts
        .sort_values(
            "collision_count",
            ascending=False,
        )
        .head(10)
        .sort_values(
            "collision_count",
            ascending=True,
        )
    )

    fig = px.bar(
        top_neighbourhoods,
        x="collision_count",
        y="neighbourhood",
        orientation="h",
        text="collision_count",
        labels={
            "collision_count": "Unique recorded KSI collisions",
            "neighbourhood": "",
        },
    )

    fig.update_traces(
        marker_color="#1f4e79",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b>"
            "<br>Unique collisions: %{x:,}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        height=500,
        plot_bgcolor="white",
        showlegend=False,
        margin={
            "l": 10,
            "r": 60,
            "t": 20,
            "b": 20,
        },
        xaxis={
            "title": "Unique recorded KSI collisions",
            "gridcolor": "#e5e5e5",
        },
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
    )

    top_three = (
        neighbourhood_counts
        .sort_values(
            "collision_count",
            ascending=False,
        )
        .head(3)
    )

    top_three_names = top_three[
        "neighbourhood"
    ].tolist()

    st.caption(
        f"{top_three_names[0]} had the highest number of unique recorded KSI "
        f"collisions, followed by {top_three_names[1]} and "
        f"{top_three_names[2]}. These are absolute counts rather than "
        "neighbourhood-specific risk rates."
    )

    st.divider()

    # ---------------------------------------------
    # Repeat-location hotspots
    # ---------------------------------------------

    st.subheader("Repeat-Location Hotspots")

    top_repeat_locations = (
        repeat_locations
        .sort_values(
            "collision_count",
            ascending=False,
        )
        .head(10)
        .copy()
    )

    repeat_display = top_repeat_locations[
        [
            "latitude_round",
            "longitude_round",
            "collision_count",
            "first_year",
            "last_year",
        ]
    ].rename(
        columns={
            "latitude_round": "Latitude",
            "longitude_round": "Longitude",
            "collision_count": "Collision count",
            "first_year": "First year",
            "last_year": "Last year",
        }
    )

    st.dataframe(
        repeat_display,
        width="stretch",
        hide_index=True,
    )

    highest_repeat = int(
        top_repeat_locations["collision_count"].max()
    )

    highest_row = top_repeat_locations.iloc[0]

    st.caption(
        f"The highest-count repeated location recorded {highest_repeat} KSI "
        f"collisions between {int(highest_row['first_year'])} and "
        f"{int(highest_row['last_year'])}. Coordinates are rounded and therefore "
        "represent approximate locations rather than exact intersection-level risk."
    )

    st.divider()

    # ---------------------------------------------
    # Interactive collision map
    # ---------------------------------------------

    st.subheader("Interactive Collision Map")

    spatial_map_df = spatial_df.dropna(
        subset=[
            "latitude",
            "longitude",
            "collision_id",
            "year",
        ]
    ).copy()

    min_year = int(
        spatial_map_df["year"].min()
    )

    max_year = int(
        spatial_map_df["year"].max()
    )

    year_range = st.slider(
        "Year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key="spatial_year_range_v3",
    )

    # Extract individual road-user groups from strings such as:
    # "driver|pedestrian"
    road_users = sorted(
        {
            road_user
            for value in spatial_map_df["road_users"].dropna().astype(str)
            for road_user in value.split("|")
        }
    )

    main_road_users = [
        "driver",
        "passenger",
        "pedestrian",
        "cyclist",
        "motorcyclist",
    ]

    selected_road_users = st.multiselect(
        "Road-user group",
        options=road_users,
        default=[
            group
            for group in main_road_users
            if group in road_users
        ],
        key="spatial_road_users_v5",
    )

    # Apply year filter
    map_view = spatial_map_df[
        spatial_map_df["year"].between(
            year_range[0],
            year_range[1],
        )
    ].copy()

    # Apply road-user filter
    # Include a collision when it contains at least one selected road-user group.
    if selected_road_users:
        map_view = map_view[
            map_view["road_users"]
            .fillna("")
            .apply(
                lambda value: any(
                    road_user in value.split("|")
                    for road_user in selected_road_users
                )
            )
        ].copy()
    else:
        map_view = map_view.iloc[0:0].copy()

    # Choose map display
    view_mode = st.radio(
        "Map view",
        [
            "Density",
            "Points",
        ],
        horizontal=True,
        key="spatial_map_mode_v2",
    )

    if map_view.empty:

        st.warning(
            "No collisions match these filters."
        )

    else:

        center = {
            "lat": 43.70,
            "lon": -79.39,
        }

        if view_mode == "Density":

            fig = px.density_map(
                map_view,
                lat="latitude",
                lon="longitude",
                radius=8,
                center=center,
                zoom=9.6,
                height=620,
                color_continuous_scale="YlOrRd",
            )

            fig.update_layout(
                coloraxis_showscale=False
            )

        else:

            hover_fields = {
                "year": True,
                "latitude": False,
                "longitude": False,
            }

            if "neighbourhood" in map_view.columns:
                hover_fields["neighbourhood"] = True

            if "road_users" in map_view.columns:
                hover_fields["road_users"] = True

            fig = px.scatter_map(
                map_view,
                lat="latitude",
                lon="longitude",
                hover_data=hover_fields,
                center=center,
                zoom=9.6,
                height=620,
            )

            fig.update_traces(
                marker={
                    "size": 6,
                    "opacity": 0.5,
                    "color": "#1f4e79",
                }
            )

        fig.update_layout(
            map_style="carto-positron",
            margin={
                "l": 0,
                "r": 0,
                "t": 0,
                "b": 0,
            },
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False
            },
        )

        st.caption(
            f"{len(map_view):,} unique collisions involving the selected "
            f"road-user groups, {year_range[0]}–{year_range[1]}. "
            "Density is relative and shows where recorded collisions concentrate, "
            "not location-specific risk, because exposure is not standardized."
        )


# =================================================
# TAB 3 — KEY FINDINGS
# =================================================

with tab_findings:

    st.subheader(
        "Key Findings & Road-Safety Implications"
    )

    st.markdown(
        """
        **1. Injury-severity prediction**

        The frozen Gradient Boosting model improved precision over the simple
        all-severe baseline while retaining very high recall. Gradient Boosting
        had the highest predefined mean-fold average precision, but its advantage
        over Random Forest was small: +0.18 percentage points in AP
        (95% CI −0.23 to +0.55), so the two models performed similarly.

        **2. Road-user type is central to prediction**

        Road-user type was the strongest predictor in permutation-importance
        analysis. However, pedestrians, cyclists, and motorcyclists already had
        extremely high severe-injury prevalence, so their high precision and recall
        provide little additional gain over the prevalence baseline.

        Population A also contains a single-retained-person subgroup in which all
        retained records are severe. This selection effect can make pooled model
        performance appear stronger. The multi-person analysis was therefore used
        as a diagnostic check, not as the primary modelling population.

        **3. Recent prevalence changes are closely related to composition**

        Recorded severe-injury prevalence was higher in recent years, but the
        vulnerable-road-user share also increased. Composition-standardized
        prevalence changed much less, and adjusted analysis found no statistically
        clear independent period effect after accounting for road-user group.

        **4. KSI collisions are spatially concentrated**

        Collision counts are concentrated in particular neighbourhoods and at some
        repeat locations. These patterns can help prioritize further road-safety
        investigation, but they are counts rather than exposure-adjusted risk rates.

        **5. Results should support investigation, not causal claims**

        The analyses identify predictive associations and recurring spatial and
        temporal patterns. They do not establish that a particular road-user
        characteristic, neighbourhood, or time period causes severe injury.
        """
    )

    st.divider()

    st.subheader(
            "Potential Road-Safety Use"
    )

    st.success(
            "The dashboard can support road-safety prioritization by highlighting repeat "
            "collision locations for site-level review, neighbourhoods with high recorded "
            "KSI counts for further investigation, vulnerable-road-user patterns for targeted "
            "safety assessment, and collision characteristics that contribute strongly to "
            "severity prediction. These findings should guide engineering review, enforcement "
            "planning, education, or exposure-adjusted safety studies rather than be treated "
            "as evidence of causal effects."
        )

    st.warning(
        "Important limitation: the available data describe recorded KSI collisions "
        "and injured persons. They do not contain complete measures of traffic volume, "
        "pedestrian or cycling exposure, population-at-risk, or trip frequency. "
        "Therefore, collision counts and severe-injury prevalence should not be "
        "interpreted as direct individual or location-specific risk."
    )