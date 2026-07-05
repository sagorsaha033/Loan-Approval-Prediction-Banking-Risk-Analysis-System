# Loan Approval Prediction & Banking Risk Analysis System

An end-to-end data analytics, machine learning, and business intelligence project built on
the Kaggle Loan Prediction dataset — covering data cleaning, statistical EDA, KPI analysis,
feature engineering, model training/tuning, explainability (SHAP), a full interactive
dashboard, SQL integration, and Power BI reporting.

Built as a portfolio project for **Data Analyst**, **Business Analyst**, and **Junior Data
Scientist** roles.

---

## Business Problem

Banks need to decide, quickly and consistently, whether to approve a loan application.
Manual underwriting is slow and can vary between officers. This project predicts loan
approval outcomes, quantifies which factors actually drive approval, identifies
higher-risk applicant segments, and explains individual predictions — not just a
black-box "yes/no."

## Key Finding

**Credit History is, by a wide margin, the dominant driver of loan approval** —
confirmed four independent ways across this project: EDA correlation, statistical
significance testing (chi-square/t-test), Random Forest feature importance, and SHAP.

Applicant income — alone or combined with coapplicant income — is **not** statistically
significant (p > 0.05). This is a genuinely counter-intuitive result that came from
testing rigorously at every phase rather than assuming income drives approval.

| Metric | Good Credit History | Bad Credit History |
|---|---|---|
| Approval Rate | 79.0% | 7.9% |

---

## Repository Structure

```
loan-prediction-project/
│
├── data/
│   ├── raw/                       # Original, untouched Kaggle CSVs
│   └── processed/                 # Cleaned + feature-engineered datasets
│
├── notebooks/                     # Google Colab-compatible, run in order
│   ├── 01_data_cleaning.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_kpi_analysis.ipynb
│   ├── 04_feature_engineering.ipynb
│   ├── 05_model_training.ipynb
│   └── 06_model_explainability.ipynb
│
├── models/                        # Trained model artifacts (.pkl)
├── reports/                       # KPI/segment CSV exports
├── sql/                           # Schema, populated SQLite db, business/analytical queries
├── dashboard/                     # Power BI-ready dataset + build spec
│
├── loan_dashboard/                 # ⭐ RECOMMENDED — full production Streamlit app
│   ├── app.py                      #   Home page + 7 sub-pages (Prediction, EDA, KPIs,
│   ├── pages/                      #   Model Performance, Explainable AI, History, About)
│   ├── utils/                      #   modular config/data/preprocessing/database logic
│   ├── models/, data/, images/     #   self-contained copies of everything it needs
│   └── database/                   #   SQLite prediction history (created at runtime)
│
├── streamlit_app/                  # Earlier, simpler single-page MVP (kept for reference —
│   └── ...                         #   superseded by loan_dashboard/, not actively maintained)
│
├── docs/
│   └── PORTFOLIO_CONTENT.md       # Resume / LinkedIn / GitHub summary write-ups
│
├── requirements.txt
├── .gitignore
└── LICENSE
```

> **Note:** `loan_dashboard/` is the complete, tested, production-quality application.
> `streamlit_app/` was an earlier single-page prototype built before the fuller spec was
> defined — it still works, but `loan_dashboard/` is what should be linked from a resume
> or LinkedIn post.

---

## Methodology

1. **Data Cleaning** — mode/grouped-median imputation, duplicate checks, IQR-based outlier
   detection (flagged, not deleted — treated as legitimate high earners rather than errors)
2. **Exploratory Data Analysis** — demographic, financial, and risk analysis backed by
   chi-square and t-test significance testing, not just visual impressions
3. **Business KPI Analysis** — approval/rejection rates, credit-history-specific KPIs,
   ranked segment-level rejection rates
4. **Feature Engineering** — Total Income, Income-to-Loan Ratio, Loan Burden Ratio, Family
   Size, Risk Category, log transforms for skew, multicollinearity checked via VIF
5. **Machine Learning** — Logistic Regression, Decision Tree, Random Forest, XGBoost;
   class-imbalance-aware, 5-fold cross-validated, overfitting-checked, and tuned via
   `RandomizedSearchCV`
6. **Model Explainability** — SHAP global summary + individual applicant waterfall
   explanations
7. **Dashboard** — production Streamlit app with live predictions, interactive Plotly EDA,
   KPI dashboard, model diagnostics, explainability, and a searchable prediction history
8. **SQL Integration** — normalized schema, populated SQLite database, business and
   analytical queries
9. **Power BI** — dashboard-ready dataset and 5-page build specification

## Results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC (CV) |
|---|---|---|---|---|---|
| Logistic Regression | 83.7% | 86.5% | 90.6% | 88.5% | 0.759 |
| Decision Tree | 84.6% | 85.9% | 92.9% | 89.3% | 0.698 |
| Random Forest (Tuned) | **84.6%** | **88.4%** | **89.4%** | **88.9%** | **0.790** |
| XGBoost | 80.5% | 88.6% | 82.4% | 85.4% | 0.775 |

**Deployed model: Random Forest (Tuned)** — selected for the best Recall and the most
reliable (cross-validated, not single-split-lucky) ROC-AUC. An overfitting check found the
untuned Random Forest and XGBoost were overfitting meaningfully (train-val ROC-AUC gaps of
0.117 and 0.172); tuning via `RandomizedSearchCV` reduced this while improving CV performance.

## Honest Limitations

- Trained on 614 rows only — real statistical uncertainty in any reported metric
- The competition test set has no labels, so true out-of-sample accuracy is unverified
- `RiskCategory` is derived from `Credit_History`, so its feature importance partly
  double-counts the same signal rather than confirming a second independent predictor
- This is a **decision-support tool**, not an automated approval system — real lending
  decisions should always involve human underwriting review

## Future Improvements

- Acquire a larger, labeled dataset to reduce estimate uncertainty and enable deeper tuning
- Correct the mild scaling-leakage in the Logistic Regression cross-validation step
  (fit `StandardScaler` inside a `Pipeline` per fold rather than on the full dataset first)
- Add a monitoring view for prediction drift once deployed against live applications
- Expand the SQL layer to a server-based database (PostgreSQL) if deployed at production scale

---

## Getting Started

```bash
git clone <your-repo-url>
cd loan-prediction-project

# Run the notebooks in order (Google Colab or local Jupyter)
# 01 -> 02 -> 03 -> 04 -> 05 -> 06

# Run the dashboard
cd loan_dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Tech Stack

**Languages & Libraries:** Python, Pandas, NumPy, Scikit-learn, XGBoost, SHAP, SciPy, Statsmodels
**Visualization:** Matplotlib, Seaborn, Plotly
**Application:** Streamlit, SQLite
**Business Intelligence:** Power BI
**Environment:** Google Colab, VS Code
**Version Control:** GitHub

## License

MIT License — see [LICENSE](LICENSE) for details.
