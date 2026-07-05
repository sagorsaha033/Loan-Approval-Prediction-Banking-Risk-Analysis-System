from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from utils import config


@dataclass
class PredictionResult:
    """Typed result object -- avoids passing around loose tuples/dicts between functions."""
    label: str                # "Approved" or "Rejected"
    probability: float        # P(Approved), 0-1
    confidence: float         # how decisively the model leans toward `label`, 0-1
    risk_level: str           # "Low Risk" / "Medium Risk" / "High Risk"
    recommendation: str       # plain-language guidance


def validate_input(raw: dict) -> list[str]:
    """Return a list of human-readable validation errors, empty if input is valid.

    Called before any feature engineering -- fail fast with clear messages rather than
    letting a bad value silently produce a nonsensical prediction.
    """
    errors = []

    if raw["ApplicantIncome"] < 0:
        errors.append("Applicant income cannot be negative.")
    if raw["CoapplicantIncome"] < 0:
        errors.append("Coapplicant income cannot be negative.")
    if raw["ApplicantIncome"] == 0 and raw["CoapplicantIncome"] == 0:
        errors.append("At least one of applicant or coapplicant income must be greater than zero.")
    if raw["LoanAmount"] <= 0:
        errors.append("Loan amount must be greater than zero.")
    if raw["Loan_Amount_Term"] <= 0:
        errors.append("Loan term must be greater than zero.")
    if raw["Dependents"] < 0:
        errors.append("Dependents cannot be negative.")
    if raw["Credit_History"] not in (0, 1):
        errors.append("Credit history must be 0 (bad) or 1 (good).")

    return errors


def engineer_features(raw: dict) -> pd.DataFrame:
    """Build the same derived features as Phase 5 Feature Engineering.

    `raw` keys expected: Gender, Married, Dependents, Education, Self_Employed,
    ApplicantIncome, CoapplicantIncome, LoanAmount, Loan_Amount_Term, Credit_History,
    Property_Area. Assumes `validate_input` has already passed.
    """
    row = dict(raw)

    total_income = row["ApplicantIncome"] + row["CoapplicantIncome"]
    row["TotalIncome"] = total_income
    row["IncomeToLoanRatio"] = total_income / row["LoanAmount"]
    row["LoanBurdenRatio"] = row["LoanAmount"] / (total_income * row["Loan_Amount_Term"])
    row["FamilySize"] = row["Dependents"] + (1 if row["Married"] == "Yes" else 0) + 1

    # RiskCategory: Credit_History is the primary gate (Phase 5 finding), IncomeToLoanRatio
    # is a secondary split within good-credit applicants only.
    if row["Credit_History"] == 0:
        row["RiskCategory"] = "High Risk"
    elif row["IncomeToLoanRatio"] < config.RISK_CATEGORY_THRESHOLD:
        row["RiskCategory"] = "Medium Risk"
    else:
        row["RiskCategory"] = "Low Risk"

    return pd.DataFrame([row])


def encode_for_model(features_df: pd.DataFrame, encoders: dict) -> pd.DataFrame:
    """Apply the exact LabelEncoders fit during training, then order columns exactly
    as the model expects (config.MODEL_FEATURE_ORDER)."""
    df_enc = features_df.copy()
    for col in config.TREE_CAT_COLS:
        df_enc[col] = encoders[col].transform(df_enc[col])
    return df_enc[config.MODEL_FEATURE_ORDER]


def _risk_level_from_probability(proba: float) -> str:
    """Business-readable risk tier from the model's approval probability."""
    if proba >= 0.75:
        return "Low Risk"
    elif proba >= 0.45:
        return "Medium Risk"
    return "High Risk"


def _recommendation(label: str, proba: float, credit_history: int) -> str:
    if label == "Approved" and proba >= 0.75:
        return (
            "Strong approval candidate. Model confidence is high, driven primarily by "
            "credit history and financial profile. Recommend proceeding with standard "
            "verification."
        )
    elif label == "Approved":
        return (
            "Borderline approval. The model leans toward approval but confidence is "
            "moderate — recommend a manual review of income documentation before finalizing."
        )
    elif credit_history == 0:
        return (
            "Recommend rejection or manual escalation. Poor credit history is the dominant "
            "factor — by a wide margin the strongest predictor of default risk in this "
            "model. Consider requiring a co-signer or additional collateral if the "
            "applicant wishes to reapply."
        )
    return (
        "Recommend rejection or manual review. Despite acceptable credit history, the "
        "overall financial profile does not meet the model's approval threshold — review "
        "income-to-loan ratio and requested amount with the applicant."
    )


def predict(model, raw: dict, encoders: dict) -> tuple[PredictionResult, pd.DataFrame]:
    """End-to-end: raw input -> engineered features -> encoded row -> PredictionResult.

    Returns both the result and the engineered feature row (useful for an
    "explain this prediction" expander in the UI).
    """
    features_df = engineer_features(raw)
    encoded_df = encode_for_model(features_df, encoders)

    proba = float(model.predict_proba(encoded_df)[0, 1])
    label = "Approved" if proba >= 0.5 else "Rejected"
    confidence = max(proba, 1 - proba)
    risk_level = _risk_level_from_probability(proba)
    recommendation = _recommendation(label, proba, raw["Credit_History"])

    result = PredictionResult(
        label=label,
        probability=proba,
        confidence=confidence,
        risk_level=risk_level,
        recommendation=recommendation,
    )
    return result, features_df
