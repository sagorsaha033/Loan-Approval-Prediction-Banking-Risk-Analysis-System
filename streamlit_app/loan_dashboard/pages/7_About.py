import streamlit as st

from utils import config, styling

st.set_page_config(page_title="About", page_icon="ℹ️", layout="centered")
styling.inject_css()

st.title("ℹ️ About This Project")

st.markdown(
    """
## Loan Approval Prediction & Banking Risk Analysis System

An end-to-end data analytics and machine learning project built on the Kaggle Loan
Prediction dataset (614 training applications, 68.7% historical approval rate).

### Business Problem
Banks need to decide, quickly and consistently, whether to approve a loan application.
This system predicts loan approval outcomes, quantifies which factors actually drive
approval, and explains *why* a specific prediction was made — not just delivering a
black-box "yes" or "no."

### Dataset
| | |
|---|---|
| Source | Kaggle "Loan Prediction Practice Problem" |
| Training rows | 614 |
| Test rows | 367 (unlabeled — competition holdout) |
| Features | 11 raw + 8 engineered |
| Target | `Loan_Status` (Y/N), 68.7% / 31.3% split |

### Machine Learning Workflow
1. **Data Cleaning** — missing value imputation, duplicate/outlier checks
2. **EDA** — demographic, financial, risk analysis with statistical significance testing
3. **KPI Analysis** — approval/rejection rates by segment
4. **Feature Engineering** — 8 engineered features, multicollinearity checked (VIF)
5. **Model Training** — 4 models, class-imbalance-aware, cross-validated, tuned
6. **Explainability** — SHAP global and individual explanations
7. **This Dashboard** — prediction, monitoring, and reporting

### Key Finding
**Credit History is, by a wide margin, the dominant driver of loan approval** —
confirmed four independent ways: EDA correlation, statistical significance testing,
Random Forest feature importance, and SHAP. Applicant income (alone or combined with
coapplicant income) is **not** statistically significant — a genuinely counter-intuitive
finding from testing rigorously rather than assuming.
"""
)

with st.expander("⚠️ Known Limitations (read before relying on this tool)"):
    for limitation in config.KNOWN_LIMITATIONS:
        st.markdown(f"- {limitation}")

st.markdown(
    """
### Tech Stack
**Languages & Libraries:** Python, Pandas, NumPy, Scikit-learn, XGBoost, SHAP
**Visualization:** Plotly, Matplotlib, Seaborn
**Application:** Streamlit, SQLite
**Business Intelligence:** Power BI (built separately)
**Environment:** Google Colab (modeling), VS Code (this app)
**Version Control:** GitHub

### Author
*Sagor Saha, www.linkedin.com/in/sagor-saha033*

### Repository
*https://github.com/sagorsaha033*
"""
)

st.markdown(
    '<p class="footer-note">This tool is a decision-support aid, not an automated '
    "approval system. Final lending decisions should always involve human underwriting "
    "review.</p>",
    unsafe_allow_html=True,
)
