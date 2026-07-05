# Portfolio & Resume Content

Ready-to-use write-ups for your resume, LinkedIn, and GitHub — written for **Data Analyst**,
**Business Analyst**, and **Junior Data Scientist** applications.

---

## Resume Project Description

**Loan Approval Prediction & Banking Risk Analysis System** | Python, SQL, Scikit-learn, Streamlit, Power BI
*Personal Project*

- Built an end-to-end ML pipeline on 614 loan applications, from data cleaning through
  deployment, achieving 84.6% accuracy and 0.79 cross-validated ROC-AUC with a tuned
  Random Forest classifier
- Conducted statistical hypothesis testing (chi-square, t-test) across 8 applicant features,
  identifying Credit History as the sole statistically significant financial risk driver
  (79.0% vs. 7.9% approval gap) while ruling out income as a significant factor
- Engineered 8 features (income ratios, risk categories, log transforms) and diagnosed/corrected
  model overfitting via cross-validation and hyperparameter tuning (RandomizedSearchCV)
- Implemented SHAP-based explainability to provide individual, human-readable justifications
  for each model prediction
- Deployed a production Streamlit application (7 pages: live prediction, interactive Plotly
  EDA, KPI dashboard, model diagnostics, explainability, SQLite-backed prediction history)
- Built a normalized SQL schema and wrote business/analytical queries answering key lending
  questions (approval drivers, risk segmentation, portfolio composition)

---

## LinkedIn Project Post

🏦 **New project: Loan Approval Prediction & Banking Risk Analysis System**

I built an end-to-end data science project to answer a deceptively simple question: what
actually drives loan approval decisions?

The data said something I didn't expect. Applicant income — even combined with a
co-applicant's income — turned out to have **no statistically significant relationship**
with approval outcome. What actually mattered, by an overwhelming margin, was credit
history: a 79% approval rate for applicants with good credit history vs. just 7.9% for
those without.

I tested that finding four separate ways — correlation analysis, statistical significance
testing, Random Forest feature importance, and SHAP explainability — before trusting it.

The project covers the full pipeline: data cleaning, EDA, KPI analysis, feature engineering,
model training (Logistic Regression → Decision Tree → Random Forest → XGBoost, tuned and
cross-validated), SHAP explainability, a production Streamlit dashboard, SQL integration,
and a Power BI reporting layer.

A few things I made sure to do rigorously rather than just "make it work":
✅ Checked for overfitting (found it in 2 of 4 models, then corrected it)
✅ Ran statistical tests instead of trusting bar charts
✅ Reported an honest, counter-intuitive finding instead of a tidy but wrong narrative

🔗 GitHub: [add your repo link]
🔗 Live demo: [add your Streamlit Cloud link, if deployed]

#DataScience #MachineLearning #Python #Streamlit #Portfolio #BankingAnalytics

---

## GitHub Repository Summary (for the repo's About section)

End-to-end loan approval prediction system: data cleaning, statistically-validated EDA,
feature engineering, 4-model comparison (tuned Random Forest deployed), SHAP explainability,
a production Streamlit dashboard, SQL integration, and Power BI reporting. Built on the
Kaggle Loan Prediction dataset.

**Topics:** `machine-learning` `data-analysis` `streamlit` `scikit-learn` `shap` `sql`
`power-bi` `banking` `risk-analysis` `python`

---

## Portfolio Write-Up (longer form, for a personal site or Notion page)

### The Problem
Banks need consistent, explainable loan approval decisions. This project builds a complete
system — from raw data to a deployed prediction tool — that not only predicts approval
outcomes but explains *why*, and surfaces which applicant segments carry the most risk.

### What Makes This Different
Most portfolio projects on this dataset stop at "train a model, report accuracy." This one
is built around testing claims rather than assuming them:

- Every EDA insight was backed by a statistical significance test, not just a bar chart
- Every model was checked for overfitting before being trusted, and 2 of 4 were found to be
  overfitting on default settings
- The headline finding — that credit history dominates and income barely matters — was
  confirmed four independent ways before being reported as fact

### What I Built
A 6-notebook pipeline (cleaning → EDA → KPIs → feature engineering → modeling →
explainability), a 7-page production Streamlit dashboard with live prediction and SQLite
history logging, a normalized SQL database with business/analytical queries, and a Power
BI reporting layer.

### What I'd Do Differently With More Data
614 rows is enough to find a strong signal (credit history) but not enough to rule out
subtler ones with confidence. With a larger dataset, I'd revisit whether income-related
features become significant at scale, and I'd correct a mild scaling-leakage issue I found
in the Logistic Regression cross-validation step.

### Links
- GitHub: [add link]
- Live dashboard: [add link, if deployed]
- Power BI dashboard: [add link/screenshot, if published]
