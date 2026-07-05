import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import styling, data_loader

st.set_page_config(page_title="Exploratory Data Analysis", page_icon="📊", layout="wide")
styling.inject_css()

st.title("📊 Exploratory Data Analysis")
st.caption("Interactive charts recreated from notebooks/02_eda.ipynb — hover, zoom, and filter freely.")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

df = data_loader.load_train_features()
overall_rate = (df["Loan_Status"] == "Y").mean()

tab_overview, tab_financial, tab_risk, tab_correlation = st.tabs(
    ["Overview", "Financial Analysis", "Risk Analysis", "Correlation"]
)

# ---------------------------------------------------------------------------
with tab_overview:
    st.subheader("Loan Status Distribution")
    status_counts = df["Loan_Status"].value_counts().rename({"Y": "Approved", "N": "Rejected"})

    fig = go.Figure(
        data=[
            go.Pie(
                labels=status_counts.index,
                values=status_counts.values,
                hole=0.5,
                marker=dict(colors=["#16A34A", "#DC2626"]),
            )
        ]
    )
    fig.update_layout(
        annotations=[dict(text=f"{overall_rate:.1%}<br>Approved", x=0.5, y=0.5, font_size=16, showarrow=False)],
        margin=dict(t=20, b=20, l=20, r=20),
    )
    st.plotly_chart(fig, width="stretch")
    st.caption(
        f"{len(df)} total applications — {status_counts.get('Approved', 0)} approved, "
        f"{status_counts.get('Rejected', 0)} rejected. This baseline ({overall_rate:.1%}) is "
        "the reference point for every segment comparison on this page."
    )

# ---------------------------------------------------------------------------
with tab_financial:
    st.subheader("Financial Distributions by Loan Status")
    st.caption(
        "A genuinely counter-intuitive finding from the EDA notebook: raw income barely "
        "differs between approved and rejected applicants — watch how much the distributions overlap."
    )

    metric = st.selectbox(
        "Choose a field to explore",
        ["ApplicantIncome", "CoapplicantIncome", "LoanAmount"],
        format_func=lambda x: {
            "ApplicantIncome": "Applicant Income",
            "CoapplicantIncome": "Co-applicant Income",
            "LoanAmount": "Loan Amount",
        }[x],
    )

    fig = px.histogram(
        df,
        x=metric,
        color="Loan_Status",
        color_discrete_map={"Y": "#16A34A", "N": "#DC2626"},
        barmode="overlay",
        opacity=0.65,
        nbins=40,
        labels={"Loan_Status": "Loan Status"},
    )
    fig.for_each_trace(lambda t: t.update(name={"Y": "Approved", "N": "Rejected"}.get(t.name, t.name)))
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig, width="stretch")

    medians = df.groupby("Loan_Status")[metric].median()
    m1, m2 = st.columns(2)
    m1.metric("Median (Approved)", f"{medians.get('Y', 0):,.0f}")
    m2.metric("Median (Rejected)", f"{medians.get('N', 0):,.0f}")

# ---------------------------------------------------------------------------
with tab_risk:
    st.subheader("Credit History — The Dominant Risk Factor")

    ch_rates = df.groupby("Credit_History")["Loan_Status"].apply(lambda s: (s == "Y").mean())
    ch_labels = {0: "Bad Credit History", 1: "Good Credit History"}

    fig_ch = go.Figure(
        go.Bar(
            x=[ch_labels[i] for i in ch_rates.index],
            y=ch_rates.values,
            marker_color=["#DC2626", "#16A34A"],
            text=[f"{v:.1%}" for v in ch_rates.values],
            textposition="outside",
        )
    )
    fig_ch.update_layout(yaxis_range=[0, 1], yaxis_tickformat=".0%", margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_ch, width="stretch")
    st.info(
        f"Good credit history: **{ch_rates.get(1, 0):.1%}** approval vs. bad credit history: "
        f"**{ch_rates.get(0, 0):.1%}** — roughly a 10x gap, confirmed statistically significant "
        "(p<0.05) in the EDA notebook.",
        icon="💡",
    )

    st.divider()
    st.subheader("Approval Rate by Property Area")

    pa_rates = df.groupby("Property_Area")["Loan_Status"].apply(lambda s: (s == "Y").mean()).sort_values()
    fig_pa = go.Figure(
        go.Bar(
            x=pa_rates.index,
            y=pa_rates.values,
            marker_color="#2563EB",
            text=[f"{v:.1%}" for v in pa_rates.values],
            textposition="outside",
        )
    )
    fig_pa.add_hline(y=overall_rate, line_dash="dash", line_color="gray",
                      annotation_text="Overall rate", annotation_position="top left")
    fig_pa.update_layout(yaxis_range=[0, 1], yaxis_tickformat=".0%", margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_pa, width="stretch")

# ---------------------------------------------------------------------------
with tab_correlation:
    st.subheader("Correlation Matrix (Numeric Features)")

    numeric_cols = [
        "ApplicantIncome", "CoapplicantIncome", "LoanAmount", "Loan_Amount_Term",
        "Credit_History", "TotalIncome", "IncomeToLoanRatio", "LoanBurdenRatio", "FamilySize",
    ]
    corr = df[numeric_cols].corr()

    fig_corr = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    fig_corr.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_corr, width="stretch")

    st.caption(
        "Two pairs stand out: `TotalIncome` vs `ApplicantIncome` (0.89) and `FamilySize` vs "
        "`Dependents` (0.93) — both expected since one is derived from the other. See the "
        "Model Performance page for how this was handled for Logistic Regression."
    )
