import plotly.express as px
import streamlit as st

from utils import styling, data_loader

st.set_page_config(page_title="KPI Dashboard", page_icon="📈", layout="wide")
styling.inject_css()

st.title("📈 KPI Dashboard")
st.caption("Sourced from notebooks/03_kpi_analysis.ipynb")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

kpis = data_loader.kpi_dict()
segment_kpis = data_loader.load_segment_kpis()

st.subheader("Executive Summary")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Applications", kpis.get("Total Applications", "—"))
c2.metric("Approval Rate", kpis.get("Approval Rate", "—"))
c3.metric("Rejection Rate", kpis.get("Rejection Rate", "—"))
c4.metric("Avg Loan Amount (k)", kpis.get("Average Loan Amount (thousands)", "—"))

c5, c6, c7, c8 = st.columns(4)
c5.metric("Avg Applicant Income", kpis.get("Average Applicant Income", "—"))
c6.metric("Avg Coapplicant Income", kpis.get("Average Coapplicant Income", "—"))
c7.metric(
    "Good Credit Approval Rate",
    kpis.get("Good Credit History Approval Rate", "—"),
    help="Approval rate among applicants with good credit history",
)
c8.metric(
    "Bad Credit Approval Rate",
    kpis.get("Bad Credit History Approval Rate", "—"),
    help="Approval rate among applicants with bad credit history — the headline risk finding",
    delta="-71.1 pts vs good credit" if "Good Credit History Approval Rate" in kpis else None,
    delta_color="inverse",
)

st.divider()
st.subheader("Segment-Level Approval & Rejection Rates")
st.caption("Every applicant segment, ranked so the highest-risk groups are easy to spot.")

feature_options = sorted(segment_kpis["Feature"].unique())
selected_features = st.multiselect("Filter by feature", options=feature_options, default=feature_options)
filtered = segment_kpis[segment_kpis["Feature"].isin(selected_features)].sort_values(
    "Rejection_Rate", ascending=False
)

tab_table, tab_chart = st.tabs(["Table", "Chart"])
with tab_table:
    st.dataframe(
        filtered.style.format({"Approval_Rate": "{:.1%}", "Rejection_Rate": "{:.1%}"}),
        width="stretch",
        hide_index=True,
    )
with tab_chart:
    filtered_sorted = filtered.sort_values("Approval_Rate")
    fig = px.bar(
        filtered_sorted,
        x="Approval_Rate",
        y=filtered_sorted["Feature"] + " = " + filtered_sorted["Segment"].astype(str),
        orientation="h",
        color="Approval_Rate",
        color_continuous_scale="RdYlGn",
        range_color=[0, 1],
        labels={"y": "Segment", "Approval_Rate": "Approval Rate"},
    )
    fig.update_layout(xaxis_tickformat=".0%", height=max(400, 28 * len(filtered_sorted)))
    st.plotly_chart(fig, width="stretch")
