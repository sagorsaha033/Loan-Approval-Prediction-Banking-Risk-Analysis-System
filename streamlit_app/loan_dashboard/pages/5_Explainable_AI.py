import numpy as np
import pandas as pd
import plotly.express as px
import shap
import streamlit as st

from utils import config, styling, data_loader, preprocessing

st.set_page_config(page_title="Explainable AI", page_icon="🧠", layout="wide")
styling.inject_css()

st.title("🧠 Explainable AI")
st.caption("Sourced from notebooks/06_model_explainability.ipynb — SHAP (SHapley Additive exPlanations)")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

model = data_loader.load_model()
encoders = data_loader.load_encoders()

st.subheader("Global Feature Impact")
tab1, tab2 = st.tabs(["SHAP Summary Plot", "Mean |SHAP| Importance"])
with tab1:
    st.image(str(config.IMAGES_DIR / "18_shap_summary.png"), width="stretch")
    st.caption(
        "Each dot is one applicant. Red = high feature value, blue = low. Position right "
        "= pushes toward Approved, left = pushes toward Rejected."
    )
with tab2:
    st.image(str(config.IMAGES_DIR / "19_shap_mean_importance.png"), width="stretch")

st.info(
    "**Key Approval Factors:** good credit history, low-risk category, favorable financial "
    "ratios (weaker, secondary signal).\n\n"
    "**Key Rejection Factors:** bad credit history, high-risk category — roughly 3-4x "
    "stronger than any other single feature.",
    icon="💡",
)

st.divider()
st.subheader("Reference Examples")
tab3, tab4 = st.tabs(["Approved Applicant", "Rejected Applicant"])
with tab3:
    st.image(str(config.IMAGES_DIR / "20_shap_waterfall_approved.png"), width="stretch")
with tab4:
    st.image(str(config.IMAGES_DIR / "21_shap_waterfall_rejected.png"), width="stretch")

st.divider()
st.subheader("🔍 Explain a Live Prediction")
st.caption(
    "Build an applicant profile below and see exactly which features drove *that specific* "
    "prediction — the same kind of explanation a loan officer would need to justify a decision."
)


@st.cache_resource(show_spinner="Preparing explainer...")
def get_explainer(_model):
    return shap.TreeExplainer(_model)


with st.form("shap_explain_form"):
    col1, col2 = st.columns(2)
    with col1:
        gender = st.selectbox("Gender", ["Male", "Female"], key="shap_gender")
        married = st.selectbox("Married", ["Yes", "No"], key="shap_married")
        dependents = st.selectbox("Dependents", [0, 1, 2, 3], key="shap_dependents")
        education = st.selectbox("Education", ["Graduate", "Not Graduate"], key="shap_education")
        self_employed = st.selectbox("Self Employed", ["No", "Yes"], key="shap_self_employed")
        property_area = st.selectbox("Property Area", ["Urban", "Semiurban", "Rural"], key="shap_property")
    with col2:
        applicant_income = st.number_input("Applicant Income", min_value=0, value=5000, step=100, key="shap_ai")
        coapplicant_income = st.number_input("Coapplicant Income", min_value=0, value=0, step=100, key="shap_ci")
        loan_amount = st.number_input("Loan Amount (thousands)", min_value=1, value=120, step=1, key="shap_la")
        loan_term = st.selectbox("Loan Term (months)", [360, 180, 120, 84, 60, 36, 12], key="shap_term")
        credit_history = st.selectbox("Credit History", ["Good (1)", "Bad (0)"], key="shap_credit")

    explain_submitted = st.form_submit_button("Explain This Prediction", type="primary", width="stretch")

if explain_submitted:
    raw_input = {
        "Gender": gender, "Married": married, "Dependents": dependents,
        "Education": education, "Self_Employed": self_employed,
        "ApplicantIncome": applicant_income, "CoapplicantIncome": coapplicant_income,
        "LoanAmount": loan_amount, "Loan_Amount_Term": loan_term,
        "Credit_History": 1 if credit_history.startswith("Good") else 0,
        "Property_Area": property_area,
    }
    errors = preprocessing.validate_input(raw_input)
    if errors:
        for err in errors:
            st.error(err, icon="⚠️")
    else:
        result, features_df = preprocessing.predict(model, raw_input, encoders)
        encoded_df = preprocessing.encode_for_model(features_df, encoders)

        explainer = get_explainer(model)
        shap_values = explainer.shap_values(encoded_df)[:, :, 1][0]

        contributions = pd.Series(shap_values, index=encoded_df.columns).sort_values(key=np.abs, ascending=False)

        st.success(
            f"Prediction: **{result.label}** ({result.probability:.1%} probability) — "
            f"top contributing factors below.",
            icon="✅" if result.label == "Approved" else "❌",
        )

        contrib_df = contributions.head(8).reset_index()
        contrib_df.columns = ["Feature", "SHAP Contribution"]
        contrib_df["Direction"] = np.where(
            contrib_df["SHAP Contribution"] > 0, "→ Approved", "→ Rejected"
        )

        fig = px.bar(
            contrib_df.sort_values("SHAP Contribution"),
            x="SHAP Contribution",
            y="Feature",
            orientation="h",
            color="SHAP Contribution",
            color_continuous_scale="RdBu",
            color_continuous_midpoint=0,
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, width="stretch")
        st.caption(
            "Positive (blue) bars push the prediction toward Approved; negative (red) bars "
            "push toward Rejected. This is computed live for this specific applicant profile."
        )
