import streamlit as st

st.set_page_config(
    page_title="Toronto KSI Injury Severity Dashboard",
    page_icon="🚦",
    layout="wide",
)

overview_page = st.Page(
    "views/overview.py",
    title="Overview",
    icon="🏠",
)

model_page = st.Page(
    "views/model_performance.py",
    title="Model Performance",
    icon="📊",
)

road_user_page = st.Page(
    "views/road_users_feature_importance.py",
    title="Road Users & Feature Importance",
    icon="🚶",
)

trends_page = st.Page(
    "views/trends_spatial_key_findings.py",
    title="Trends, Spatial Analysis & Key Findings",
    icon="🗺️",
)

navigation = st.navigation(
    [
        overview_page,
        model_page,
        road_user_page,
        trends_page,
    ]
)

navigation.run()