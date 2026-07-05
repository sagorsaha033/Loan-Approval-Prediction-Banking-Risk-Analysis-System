"""
app.py -- Home page and entry point for the Loan Approval Prediction & Banking Risk
Analysis dashboard.

Run from the loan_dashboard/ folder:
    streamlit run app.py
"""

import streamlit as st

from utils import config, styling, data_loader

st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)
styling.inject_css()

# --- Header ---
st.title(f"{config.APP_ICON} Loan Approval Prediction & Banking Risk Analysis System")
st.caption("A production-quality ML dashboard for loan approval prediction and portfolio risk analysis.")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

st.divider()

# --- Business Problem ---
col_left, col_right = st.columns([3, 2])

with col_left:
    st.subheader("Business Problem")
    st.markdown(
        """
        Banks need to decide, quickly and consistently, whether to approve a loan
        application. Manual underwriting is slow and can be inconsistent across officers.
        This system predicts loan approval outcomes from applicant data, quantifies which
        factors actually drive approval, and surfaces risk segments the bank should pay
        closer attention to — with every prediction explained, not just delivered as a
        black-box "yes" or "no."
        """
    )

    st.subheader("Dataset Summary")
    kpis = data_loader.kpi_dict()
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Total Applications", kpis.get("Total Applications", "—"))
    d2.metric("Approval Rate", kpis.get("Approval Rate", "—"))
    d3.metric("Features Engineered", "8")
    d4.metric("Models Compared", "4")

with col_right:
    st.subheader("ML Workflow")
    st.markdown(
        """
        1. **Data Cleaning** — missing values, duplicates, outliers
        2. **EDA** — demographic, financial, risk analysis + statistical testing
        3. **KPI Analysis** — approval/rejection rates by segment
        4. **Feature Engineering** — 8 engineered features, multicollinearity checked
        5. **Model Training** — 4 models, cross-validated, tuned
        6. **Explainability** — SHAP global + individual explanations
        7. **This Dashboard** — prediction, monitoring, and reporting
        """
    )

st.divider()

# --- Key Finding Callout ---
st.info(
    "**Key finding:** Credit History is, by a wide margin, the dominant driver of loan "
    "approval — confirmed four independent ways (correlation, statistical testing, "
    "feature importance, and SHAP). Applicant income alone is **not** statistically "
    "significant, a genuinely counter-intuitive result from testing rigorously rather "
    "than assuming.",
    icon="💡",
)

st.divider()

# --- Navigation Cards ---
st.subheader("Explore the Dashboard")
nav_col1, nav_col2 = st.columns(2)

with nav_col1:
    st.markdown(
        styling.nav_card("🔮", "Loan Prediction", "Enter applicant details and get a live, explained prediction."),
        unsafe_allow_html=True,
    )
    st.markdown(
        styling.nav_card("📊", "Exploratory Data Analysis", "Interactive charts recreated from the EDA notebook."),
        unsafe_allow_html=True,
    )
    st.markdown(
        styling.nav_card("📈", "KPI Dashboard", "Business KPIs and segment-level approval/rejection rates."),
        unsafe_allow_html=True,
    )
    st.markdown(
        styling.nav_card("🕒", "Prediction History", "Every prediction made in this app, searchable and exportable."),
        unsafe_allow_html=True,
    )

with nav_col2:
    st.markdown(
        styling.nav_card("🤖", "Model Performance", "How the 4 candidate models compare, and why Random Forest won."),
        unsafe_allow_html=True,
    )
    st.markdown(
        styling.nav_card("🧠", "Explainable AI", "SHAP-based explanations, global and per-applicant."),
        unsafe_allow_html=True,
    )
    st.markdown(
        styling.nav_card("ℹ️", "About", "Project background, methodology, tech stack, and known limitations."),
        unsafe_allow_html=True,
    )

st.markdown(
    '<p class="footer-note">Built with Python, Scikit-learn, SHAP, and Streamlit · '
    "This tool is a decision-support aid, not an automated approval system.</p>",
    unsafe_allow_html=True,
)
