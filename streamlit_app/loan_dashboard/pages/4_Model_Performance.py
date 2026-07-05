import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import confusion_matrix, roc_curve, precision_recall_curve, roc_auc_score
from sklearn.model_selection import train_test_split

from utils import config, styling, data_loader

st.set_page_config(page_title="Model Performance", page_icon="🤖", layout="wide")
styling.inject_css()

st.title("🤖 Model Performance")
st.caption("Sourced from notebooks/05_model_training.ipynb")

problems = data_loader.check_artifacts_exist()
if problems:
    st.error("Some required files are missing:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

comparison = data_loader.load_model_comparison()
model = data_loader.load_model()
encoders = data_loader.load_encoders()
train_df = data_loader.load_train_features()

st.subheader("Model Comparison")
st.caption(
    "4 models trained with class-imbalance handling, evaluated on a held-out split and "
    "5-fold cross-validation."
)

numeric_cols = [c for c in comparison.columns if c != "Model"]
st.dataframe(
    comparison.style.format({c: "{:.3f}" for c in numeric_cols}).highlight_max(
        subset=["ROC-AUC", "CV ROC-AUC (mean)"], color="#164e3d"
    ),
    width="stretch",
    hide_index=True,
)

st.info(
    "**Deployed model: Random Forest (Tuned).** Chosen for the best Recall and the most "
    "reliable (cross-validated) ROC-AUC — not just the highest single-split score. "
    "Logistic Regression's single-split ROC-AUC is slightly higher (0.869 vs 0.860) but "
    "less trustworthy than Random Forest's cross-validated result (0.790 vs 0.759).",
    icon="✅",
)


@st.cache_data(show_spinner="Recomputing validation diagnostics...")
def get_validation_predictions():
    """Recreate the exact same 80/20 stratified split used in training, so these
    diagnostics reflect the actual deployed model rather than stale saved images."""
    df = train_df.copy()
    df["Target"] = (df["Loan_Status"] == "Y").astype(int)

    df_enc = df.copy()
    for c in config.TREE_CAT_COLS:
        df_enc[c] = encoders[c].transform(df_enc[c])

    X = df_enc[config.MODEL_FEATURE_ORDER]
    y = df_enc["Target"]

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    proba = model.predict_proba(X_val)[:, 1]
    pred = (proba >= 0.5).astype(int)
    return y_val.values, pred, proba


y_val, y_pred, y_proba = get_validation_predictions()

st.divider()
st.subheader("Feature Importance")
importances = dict(zip(model.feature_names_in_, model.feature_importances_))
imp_sorted = dict(sorted(importances.items(), key=lambda x: x[1], reverse=True))

fig_imp = px.bar(
    x=list(imp_sorted.values()),
    y=list(imp_sorted.keys()),
    orientation="h",
    color=list(imp_sorted.values()),
    color_continuous_scale="Blues",
    labels={"x": "Importance", "y": "Feature"},
)
fig_imp.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
st.plotly_chart(fig_imp, width="stretch")
st.caption(
    "⚠️ `RiskCategory` is derived from `Credit_History` (Phase 5), so its importance "
    "partly double-counts the same signal rather than representing an independent factor."
)

st.divider()
tab_cm, tab_roc, tab_pr = st.tabs(["Confusion Matrix", "ROC Curve", "Precision-Recall Curve"])

with tab_cm:
    cm = confusion_matrix(y_val, y_pred)
    fig_cm = px.imshow(
        cm,
        text_auto=True,
        x=["Predicted Rejected", "Predicted Approved"],
        y=["Actually Rejected", "Actually Approved"],
        color_continuous_scale="Blues",
    )
    fig_cm.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_cm, width="stretch")
    st.caption(
        "Top-right cell matters most for a bank: applicants who were actually high-risk "
        "but predicted 'Approved'."
    )

with tab_roc:
    fpr, tpr, _ = roc_curve(y_val, y_proba)
    auc = roc_auc_score(y_val, y_proba)
    fig_roc = go.Figure()
    fig_roc.add_trace(go.Scatter(x=fpr, y=tpr, mode="lines", name=f"Random Forest (AUC={auc:.3f})",
                                   line=dict(color="#2563EB", width=3)))
    fig_roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Random guess",
                                   line=dict(color="gray", dash="dash")))
    fig_roc.update_layout(xaxis_title="False Positive Rate", yaxis_title="True Positive Rate")
    st.plotly_chart(fig_roc, width="stretch")

with tab_pr:
    precision, recall, _ = precision_recall_curve(y_val, y_proba)
    fig_pr = go.Figure()
    fig_pr.add_trace(go.Scatter(x=recall, y=precision, mode="lines", fill="tozeroy",
                                  line=dict(color="#16A34A", width=3)))
    fig_pr.update_layout(xaxis_title="Recall", yaxis_title="Precision")
    st.plotly_chart(fig_pr, width="stretch")
    st.caption(
        "More informative than ROC on an imbalanced target — shows the real trade-off "
        "between catching approved applicants (recall) and avoiding false approvals (precision)."
    )
