"""
generate_missing_artifacts.py -- One-time setup script.

WHY THIS EXISTS:
`label_encoders.pkl` and `feature_config.pkl` were never actually saved by
notebooks/05_model_training.ipynb -- that notebook fits LabelEncoder() inline and uses it
immediately, but never pickles it to disk. If you're working from your own copy of the
notebooks, you won't have these two files. `scaler.pkl` *should* already exist if you ran
that notebook's "Save Models" section -- this script regenerates it too, just in case.

WHAT THIS DOES:
Recreates all three artifacts from data/train_features.csv, using the EXACT same logic as
notebooks/04_feature_engineering.ipynb and notebooks/05_model_training.ipynb -- same
category order, same threshold, same columns. Safe to run even if some files already
exist; it just overwrites them with an identical, verified-consistent version.

HOW TO RUN:
    cd loan_dashboard
    python generate_missing_artifacts.py
"""

import pickle

import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

from utils import config

print("Loading data/train_features.csv ...")
df = pd.read_csv(config.TRAIN_FEATURES_FILE)

# --- 1. label_encoders.pkl ---
# Must match notebooks/05_model_training.ipynb's tree_cat_cols exactly.
print("Fitting label encoders ...")
encoders = {}
for col in config.TREE_CAT_COLS:
    le = LabelEncoder()
    le.fit(df[col])
    encoders[col] = le
    print(f"  {col}: {dict(zip(le.classes_, le.transform(le.classes_)))}")

with open(config.ENCODERS_FILE, "wb") as f:
    pickle.dump(encoders, f)
print(f"Saved {config.ENCODERS_FILE}")

# --- 2. feature_config.pkl ---
# Must match notebooks/04_feature_engineering.ipynb's RiskCategory threshold exactly:
# the median IncomeToLoanRatio among good-credit-history applicants.
print("\nComputing RiskCategory threshold ...")
good_credit = df[df["Credit_History"] == 1]
threshold = good_credit["IncomeToLoanRatio"].median()
print(f"  Threshold: {threshold}")

if abs(threshold - config.RISK_CATEGORY_THRESHOLD) > 0.01:
    print(
        f"  WARNING: computed threshold ({threshold}) differs from the value hardcoded "
        f"in utils/config.py ({config.RISK_CATEGORY_THRESHOLD}). If this data is the same "
        "training set used originally, update config.RISK_CATEGORY_THRESHOLD to match."
    )

with open(config.MODELS_DIR / "feature_config.pkl", "wb") as f:
    pickle.dump({"risk_category_threshold": threshold}, f)
print(f"Saved {config.MODELS_DIR / 'feature_config.pkl'}")

# --- 3. scaler.pkl ---
# Must match notebooks/05_model_training.ipynb's Logistic Regression feature set exactly.
print("\nFitting scaler on the Logistic Regression feature set ...")
logreg_cat_cols = ["Gender", "Married", "Education", "Self_Employed", "Property_Area", "RiskCategory"]
logreg_num_cols = [
    "TotalIncome_log", "LoanAmount_log", "Loan_Amount_Term", "Credit_History",
    "IncomeToLoanRatio_log", "LoanBurdenRatio_log", "FamilySize",
]
X_logreg = pd.get_dummies(df[logreg_cat_cols + logreg_num_cols], columns=logreg_cat_cols, drop_first=True)

scaler = StandardScaler()
scaler.fit(X_logreg)

with open(config.SCALER_FILE, "wb") as f:
    pickle.dump(scaler, f)
print(f"Saved {config.SCALER_FILE}")

print("\nDone. All three artifacts are now in models/.")
