import streamlit as st


def inject_css():
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
        background-color: #eef3f8;
        }

        [data-testid="stSidebar"] {
            min-width: 300px;
            max-width: 300px;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .dashboard-hero {
            padding: 1.5rem 1.75rem;
            border-radius: 18px;
            background: linear-gradient(
                135deg,
                rgba(30, 64, 175, 0.10),
                rgba(14, 165, 233, 0.08)
            );
            border: 1px solid rgba(100, 116, 139, 0.18);
            margin-bottom: 1.5rem;
        }

        .dashboard-hero h1 {
            margin: 0;
            font-size: 2.2rem;
            font-weight: 700;
        }

        .dashboard-hero p {
            margin-top: 0.6rem;
            margin-bottom: 0;
            font-size: 1rem;
            opacity: 0.8;
        }

        .kpi-card {
            padding: 1.15rem 1.2rem;
            border-radius: 16px;
            border: 1px solid rgba(100, 116, 139, 0.18);
            background: #ffffff;
            min-height: 120px;
        }

        .kpi-label {
            font-size: 0.85rem;
            opacity: 0.7;
            margin-bottom: 0.4rem;
        }

        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle):
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi(label, value):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )