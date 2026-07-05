-- sql/kpi_queries.sql
-- Business KPI queries -- SQL recreation of notebooks/03_kpi_analysis.ipynb.
-- Each query is standalone and can be run independently in any SQLite client.

-- ============================================================
-- 1. Core Portfolio KPIs
-- ============================================================
-- Total applications, approved/rejected counts, approval/rejection rate in one row.
-- Why: this is the first table a lending manager checks -- the headline numbers.
SELECT
    COUNT(*)                                                    AS total_applications,
    SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END)          AS approved_loans,
    SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END)          AS rejected_loans,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rejection_rate_pct
FROM applications;


-- ============================================================
-- 2. Financial KPIs
-- ============================================================
-- Average loan amount and applicant income, overall and split by outcome.
-- Why: checks whether financial size alone differs between approved/rejected
-- (Phase 3/4 found it barely does -- this query is how a bank would verify that
-- claim directly in SQL rather than trusting a notebook's word for it).
SELECT
    loan_status,
    COUNT(*)                              AS application_count,
    ROUND(AVG(loan_amount), 1)            AS avg_loan_amount,
    ROUND(AVG(applicant_income), 0)        AS avg_applicant_income,
    ROUND(AVG(coapplicant_income), 0)      AS avg_coapplicant_income,
    ROUND(AVG(loan_amount_term), 0)        AS avg_loan_term_months
FROM applications
GROUP BY loan_status;


-- ============================================================
-- 3. Credit History Approval Rate (the headline risk KPI)
-- ============================================================
-- Why: this is, by a wide margin, the single most important KPI found across every
-- phase of this project -- roughly a 10x approval gap between good and bad credit history.
SELECT
    CASE WHEN credit_history = 1 THEN 'Good Credit History' ELSE 'Bad Credit History' END AS credit_history_group,
    COUNT(*)                                                             AS applications,
    SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END)                   AS approved,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY credit_history
ORDER BY credit_history DESC;


-- ============================================================
-- 4. Approval Rate by Property Area
-- ============================================================
-- Why: secondary risk signal (Semiurban > Urban > Rural) -- useful for regional
-- lending policy, though far weaker than credit history (see analytical_queries.sql
-- for the interaction between the two).
SELECT
    property_area,
    COUNT(*)                                                             AS applications,
    SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END)                   AS approved,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY property_area
ORDER BY approval_rate_pct DESC;


-- ============================================================
-- 5. Approval Rate by Education and Marital Status
-- ============================================================
-- Why: both were confirmed statistically significant in Phase 3 -- real, if secondary,
-- factors worth tracking as lending-policy KPIs.
SELECT
    education,
    married,
    COUNT(*)                                                             AS applications,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY education, married
ORDER BY approval_rate_pct DESC;


-- ============================================================
-- 6. Risk Category Distribution
-- ============================================================
-- Why: shows portfolio composition by the engineered risk tier -- how many
-- applicants fall into each risk bucket, and their real approval outcomes.
SELECT
    risk_category,
    COUNT(*)                                                             AS applications,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM applications), 1)     AS pct_of_portfolio,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY risk_category
ORDER BY approval_rate_pct ASC;
