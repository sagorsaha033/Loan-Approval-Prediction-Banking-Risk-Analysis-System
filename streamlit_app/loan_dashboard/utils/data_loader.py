from __future__ import annotations

import pickle
from typing import Any

import pandas as pd
import streamlit as st

from utils import config


@st.cache_resource(show_spinner="Loading model...")
def load_model() -> Any:
    """Load the tuned Random Forest model (Phase 6, production model)."""
    with open(config.MODEL_FILE, "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner="Loading encoders...")
def load_encoders() -> dict:
    """Load the LabelEncoders fit during training -- reused via .transform(), never refit,
    so category-to-number mappings can never drift from what the model was trained on."""
    with open(config.ENCODERS_FILE, "rb") as f:
        return pickle.load(f)


@st.cache_data(show_spinner="Loading KPI summary...")
def load_kpi_summary() -> pd.DataFrame:
    return pd.read_csv(config.KPI_SUMMARY_FILE)


@st.cache_data(show_spinner="Loading segment KPIs...")
def load_segment_kpis() -> pd.DataFrame:
    return pd.read_csv(config.SEGMENT_KPI_FILE)


@st.cache_data(show_spinner="Loading model comparison...")
def load_model_comparison() -> pd.DataFrame:
    return pd.read_csv(config.MODEL_COMPARISON_FILE)


@st.cache_data(show_spinner="Loading training data...")
def load_train_features() -> pd.DataFrame:
    """The engineered training dataset (Phase 5 output) -- used to recreate EDA charts
    interactively with Plotly rather than embedding static images where possible."""
    return pd.read_csv(config.TRAIN_FEATURES_FILE)


def kpi_dict() -> dict:
    """KPI summary as a simple {name: value} lookup, for metric cards."""
    df = load_kpi_summary()
    return dict(zip(df["KPI"], df["Value"]))


def check_artifacts_exist() -> list[str]:
    """Return a list of human-readable problems if any required artifact is missing,
    so pages can show one clear error instead of a raw FileNotFoundError traceback."""
    problems = []
    required = {
        "Model file": config.MODEL_FILE,
        "Label encoders": config.ENCODERS_FILE,
        "KPI summary": config.KPI_SUMMARY_FILE,
        "Segment KPIs": config.SEGMENT_KPI_FILE,
        "Model comparison": config.MODEL_COMPARISON_FILE,
        "Training features": config.TRAIN_FEATURES_FILE,
    }
    for label, path in required.items():
        if not path.exists():
            problems.append(f"{label} not found at `{path}`")
    return problems
