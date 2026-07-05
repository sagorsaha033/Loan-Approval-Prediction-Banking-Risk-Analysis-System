-- sql/schema.sql
-- Database schema for the Loan Approval Prediction & Banking Risk Analysis System.
--
-- Single denormalized `applications` table. A fully normalized design (separate
-- Applicant, Loan, Property tables joined by foreign keys) is possible, but this
-- dataset is a single flat CSV of 614 independent applications with no repeating
-- applicants or shared properties -- normalizing would add JOIN overhead with no
-- real integrity benefit here. Kept flat, deliberately, for that reason.
--
-- Compatible with SQLite (used for this project) and portable to MySQL/PostgreSQL
-- with minor type adjustments (INTEGER/REAL map directly; TEXT -> VARCHAR).

DROP TABLE IF EXISTS applications;

CREATE TABLE applications (
    loan_id                  TEXT PRIMARY KEY,        -- e.g. 'LP001002', unique application reference
    gender                   TEXT NOT NULL CHECK (gender IN ('Male', 'Female')),
    married                  TEXT NOT NULL CHECK (married IN ('Yes', 'No')),
    dependents                INTEGER NOT NULL CHECK (dependents >= 0),
    education                 TEXT NOT NULL CHECK (education IN ('Graduate', 'Not Graduate')),
    self_employed              TEXT NOT NULL CHECK (self_employed IN ('Yes', 'No')),
    applicant_income           INTEGER NOT NULL CHECK (applicant_income >= 0),
    coapplicant_income         REAL NOT NULL CHECK (coapplicant_income >= 0),
    loan_amount                REAL NOT NULL CHECK (loan_amount > 0),           -- in thousands
    loan_amount_term            REAL NOT NULL CHECK (loan_amount_term > 0),      -- in months
    credit_history              INTEGER NOT NULL CHECK (credit_history IN (0, 1)),
    property_area               TEXT NOT NULL CHECK (property_area IN ('Urban', 'Semiurban', 'Rural')),
    loan_status                  TEXT NOT NULL CHECK (loan_status IN ('Y', 'N')),  -- target: Y=Approved, N=Rejected

    -- Engineered features (Phase 5), stored alongside raw fields so SQL queries
    -- don't need to recompute them -- matches what the trained model actually used.
    total_income                 REAL NOT NULL,
    income_to_loan_ratio          REAL NOT NULL,
    loan_burden_ratio              REAL NOT NULL,
    family_size                    INTEGER NOT NULL,
    risk_category                   TEXT NOT NULL CHECK (risk_category IN ('Low Risk', 'Medium Risk', 'High Risk'))
);

-- Indexes on columns used repeatedly in WHERE/GROUP BY across kpi_queries.sql and
-- analytical_queries.sql -- credit_history and property_area are the two heaviest-used
-- filters given the Phase 3-7 findings that these are the dominant risk factors.
CREATE INDEX idx_applications_credit_history ON applications (credit_history);
CREATE INDEX idx_applications_property_area ON applications (property_area);
CREATE INDEX idx_applications_loan_status ON applications (loan_status);
CREATE INDEX idx_applications_risk_category ON applications (risk_category);
