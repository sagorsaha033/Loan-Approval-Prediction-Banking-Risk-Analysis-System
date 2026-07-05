from pathlib import Path

# --- Paths (resolved relative to this file, so the app works regardless of the
#     working directory it's launched from) ---
BASE_DIR: Path = Path(__file__).resolve().parent.parent
MODELS_DIR: Path = BASE_DIR / "models"
DATA_DIR: Path = BASE_DIR / "data"
IMAGES_DIR: Path = BASE_DIR / "images"
DATABASE_DIR: Path = BASE_DIR / "database"
DATABASE_PATH: Path = DATABASE_DIR / "predictions.db"

# --- Model artifact filenames ---
MODEL_FILE = MODELS_DIR / "random_forest.pkl"
ENCODERS_FILE = MODELS_DIR / "label_encoders.pkl"
SCALER_FILE = MODELS_DIR / "scaler.pkl"
MODEL_COMPARISON_FILE = DATA_DIR / "model_comparison.csv"

# --- Data filenames ---
KPI_SUMMARY_FILE = DATA_DIR / "kpi_summary.csv"
SEGMENT_KPI_FILE = DATA_DIR / "segment_kpis.csv"
TRAIN_FEATURES_FILE = DATA_DIR / "train_features.csv"

# --- Feature engineering constants (must match notebooks/04_feature_engineering.ipynb
#     and notebooks/05_model_training.ipynb exactly -- see 06_model_explainability.ipynb
#     for how these were derived) ---
RISK_CATEGORY_THRESHOLD = 41.67  # median IncomeToLoanRatio among good-credit training applicants

TREE_CAT_COLS = ["Gender", "Married", "Education", "Self_Employed", "Property_Area", "RiskCategory"]
TREE_NUM_COLS = [
    "Dependents", "ApplicantIncome", "CoapplicantIncome", "LoanAmount",
    "Loan_Amount_Term", "Credit_History", "TotalIncome", "IncomeToLoanRatio",
    "LoanBurdenRatio", "FamilySize",
]
MODEL_FEATURE_ORDER = TREE_CAT_COLS + TREE_NUM_COLS

# --- Known model limitations (Step 0 analysis) -- surfaced in the UI rather than hidden ---
KNOWN_LIMITATIONS = [
    "Trained on 614 rows only -- any reported metric carries real statistical uncertainty.",
    "The competition test set has no labels, so true out-of-sample accuracy is unverified.",
    "RiskCategory is derived from Credit_History, so its feature importance partly "
    "double-counts the same signal rather than confirming a second independent predictor.",
    "The cross-validated ROC-AUC (0.79) was computed with scaling fit before the CV split "
    "for the Logistic Regression baseline -- a mild leakage risk flagged for correction, "
    "not present in the Random Forest metrics used for production predictions.",
]

# --- UI / Color palette (kept in one place for visual consistency across pages) ---
COLORS = {
    "primary": "#2563EB",      # blue -- primary actions, key metrics
    "success": "#16A34A",      # green -- approved / positive
    "danger": "#DC2626",       # red -- rejected / high risk
    "warning": "#D97706",      # amber -- medium risk / caution
    "neutral": "#64748B",      # slate -- secondary text
    "background": "#0F172A",   # dark slate -- card backgrounds (dark theme friendly)
    "surface": "#1E293B",
}

RISK_COLORS = {
    "Low Risk": COLORS["success"],
    "Medium Risk": COLORS["warning"],
    "High Risk": COLORS["danger"],
}

APP_TITLE = "Loan Approval Prediction & Banking Risk Analysis"
APP_ICON = "🏦"
