import streamlit as st

from utils import config, styling, data_loader, preprocessing, database

st.set_page_config(page_title="Loan Prediction", page_icon="🔮", layout="wide")
styling.inject_css()
database.init_db()

st.title("🔮 Loan Approval Prediction")
st.caption("Enter applicant details to get a live, explained prediction from the trained model.")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

model = data_loader.load_model()
encoders = data_loader.load_encoders()

with st.form("loan_prediction_form"):
    st.subheader("Applicant Details")
    col1, col2 = st.columns(2)

    with col1:
        gender = st.selectbox("Gender", ["Male", "Female"])
        married = st.selectbox("Married", ["Yes", "No"])
        dependents = st.selectbox("Dependents", [0, 1, 2, 3], help="3 represents '3 or more'")
        education = st.selectbox("Education", ["Graduate", "Not Graduate"])
        self_employed = st.selectbox("Self Employed", ["No", "Yes"])
        property_area = st.selectbox("Property Area", ["Urban", "Semiurban", "Rural"])

    with col2:
        applicant_income = st.number_input("Applicant Income (monthly)", min_value=0, value=5000, step=100)
        coapplicant_income = st.number_input("Coapplicant Income (monthly)", min_value=0, value=0, step=100)
        loan_amount = st.number_input("Loan Amount (in thousands)", min_value=0, value=120, step=1)
        loan_term = st.selectbox("Loan Term (months)", [360, 180, 120, 84, 60, 36, 12], index=0)
        credit_history = st.selectbox(
            "Credit History", ["Good (1)", "Bad (0)"],
            help="Has the applicant repaid past debts on time?",
        )

    submitted = st.form_submit_button("Predict Approval", type="primary", width='stretch')

if submitted:
    raw_input = {
        "Gender": gender,
        "Married": married,
        "Dependents": dependents,
        "Education": education,
        "Self_Employed": self_employed,
        "ApplicantIncome": applicant_income,
        "CoapplicantIncome": coapplicant_income,
        "LoanAmount": loan_amount,
        "Loan_Amount_Term": loan_term,
        "Credit_History": 1 if credit_history.startswith("Good") else 0,
        "Property_Area": property_area,
    }

    errors = preprocessing.validate_input(raw_input)
    if errors:
        for err in errors:
            st.error(err, icon="⚠️")
    else:
        result, features_df = preprocessing.predict(model, raw_input, encoders)
        database.log_prediction(raw_input, result.label, result.probability, result.risk_level)

        st.divider()
        st.subheader("Prediction Result")

        r1, r2, r3, r4 = st.columns(4)
        with r1:
            if result.label == "Approved":
                st.success(f"**{result.label}**", icon="✅")
            else:
                st.error(f"**{result.label}**", icon="❌")
        r2.metric("Approval Probability", f"{result.probability:.1%}")
        r3.metric("Confidence Score", f"{result.confidence:.1%}")
        risk_icon = {"Low Risk": "🟢", "Medium Risk": "🟡", "High Risk": "🔴"}[result.risk_level]
        r4.metric("Risk Level", f"{risk_icon} {result.risk_level}")

        st.info(f"**Recommendation:** {result.recommendation}", icon="💡")

        with st.expander("See computed features behind this prediction"):
            st.dataframe(features_df, width='stretch')

        st.caption(
            "✅ This prediction has been logged to history. "
            "This is a decision-support tool, not an automated final decision — "
            "final lending decisions should always involve human underwriting review."
        )
