"""
utils/database.py -- SQLite persistence for prediction history.

This step provides schema initialization and write (log_prediction) so the Loan
Prediction page can record every prediction made. Read/search/filter/delete/export
functions are added in the Prediction History page step, in this same module, to keep
all database logic in one place.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime

from utils import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    gender TEXT NOT NULL,
    married TEXT NOT NULL,
    dependents INTEGER NOT NULL,
    education TEXT NOT NULL,
    self_employed TEXT NOT NULL,
    applicant_income REAL NOT NULL,
    coapplicant_income REAL NOT NULL,
    loan_amount REAL NOT NULL,
    loan_amount_term REAL NOT NULL,
    credit_history INTEGER NOT NULL,
    property_area TEXT NOT NULL,
    prediction TEXT NOT NULL,
    probability REAL NOT NULL,
    risk_level TEXT NOT NULL
);
"""


@contextmanager
def get_connection():
    """Context-managed SQLite connection -- ensures the connection is always closed,
    even if an error occurs mid-query."""
    config.DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create the predictions table if it doesn't already exist. Safe to call on
    every app startup -- CREATE TABLE IF NOT EXISTS is a no-op if it's already there."""
    with get_connection() as conn:
        conn.execute(SCHEMA)


def log_prediction(raw_input: dict, label: str, probability: float, risk_level: str) -> None:
    """Insert one prediction record. Called right after a prediction is made on the
    Loan Prediction page."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO predictions (
                timestamp, gender, married, dependents, education, self_employed,
                applicant_income, coapplicant_income, loan_amount, loan_amount_term,
                credit_history, property_area, prediction, probability, risk_level
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().isoformat(timespec="seconds"),
                raw_input["Gender"],
                raw_input["Married"],
                raw_input["Dependents"],
                raw_input["Education"],
                raw_input["Self_Employed"],
                raw_input["ApplicantIncome"],
                raw_input["CoapplicantIncome"],
                raw_input["LoanAmount"],
                raw_input["Loan_Amount_Term"],
                raw_input["Credit_History"],
                raw_input["Property_Area"],
                label,
                probability,
                risk_level,
            ),
        )


def get_all_predictions() -> "pd.DataFrame":
    """Return every logged prediction as a DataFrame, most recent first."""
    import pandas as pd

    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM predictions ORDER BY id DESC").fetchall()
    return pd.DataFrame([dict(r) for r in rows])


def delete_prediction(record_id: int) -> None:
    """Delete a single prediction record by id."""
    with get_connection() as conn:
        conn.execute("DELETE FROM predictions WHERE id = ?", (record_id,))


def delete_all_predictions() -> None:
    """Clear the entire prediction history."""
    with get_connection() as conn:
        conn.execute("DELETE FROM predictions")
