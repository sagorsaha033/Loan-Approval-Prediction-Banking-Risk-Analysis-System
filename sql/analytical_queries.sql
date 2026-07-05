-- sql/analytical_queries.sql
-- Deeper analytical queries -- SQL recreation of the segment and interaction
-- analysis from notebooks/02_eda.ipynb and notebooks/04_feature_engineering.ipynb.

-- ============================================================
-- 1. Rejection Rate Ranking Across All Segments
-- ============================================================
-- Why: answers "which customer groups have higher rejection rates" directly, in
-- one ranked list, rather than one query per feature. Recreates
-- notebooks/02_eda.ipynb section 8 in SQL. UNION ALL combines each feature's
-- segment breakdown into a single sortable result set.
SELECT 'Gender' AS feature, gender AS segment,
       COUNT(*) AS applications,
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rejection_rate_pct
FROM applications GROUP BY gender

UNION ALL

SELECT 'Married', married,
       COUNT(*),
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM applications GROUP BY married

UNION ALL

SELECT 'Education', education,
       COUNT(*),
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM applications GROUP BY education

UNION ALL

SELECT 'Self_Employed', self_employed,
       COUNT(*),
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM applications GROUP BY self_employed

UNION ALL

SELECT 'Property_Area', property_area,
       COUNT(*),
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM applications GROUP BY property_area

UNION ALL

SELECT 'Credit_History', CASE WHEN credit_history = 1 THEN 'Good' ELSE 'Bad' END,
       COUNT(*),
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'N' THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM applications GROUP BY credit_history

ORDER BY rejection_rate_pct DESC;


-- ============================================================
-- 2. Interaction: Credit History x Property Area
-- ============================================================
-- Why: recreates the Phase 3 finding that Credit History dominates regardless of
-- location -- Property Area is a secondary adjustment, not an independent factor
-- of similar weight. A pivot-style query using conditional aggregation (SQLite has
-- no native PIVOT).
SELECT
    CASE WHEN credit_history = 1 THEN 'Good Credit' ELSE 'Bad Credit' END AS credit_history_group,
    ROUND(100.0 * SUM(CASE WHEN property_area = 'Urban' AND loan_status = 'Y' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN property_area = 'Urban' THEN 1 ELSE 0 END), 0), 1) AS urban_approval_pct,
    ROUND(100.0 * SUM(CASE WHEN property_area = 'Semiurban' AND loan_status = 'Y' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN property_area = 'Semiurban' THEN 1 ELSE 0 END), 0), 1) AS semiurban_approval_pct,
    ROUND(100.0 * SUM(CASE WHEN property_area = 'Rural' AND loan_status = 'Y' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN property_area = 'Rural' THEN 1 ELSE 0 END), 0), 1) AS rural_approval_pct
FROM applications
GROUP BY credit_history;


-- ============================================================
-- 3. Income Bracket Analysis
-- ============================================================
-- Why: buckets applicants into income brackets to check whether approval rate
-- climbs with income -- Phase 3/4 found it largely doesn't; this query lets anyone
-- verify that claim themselves rather than taking the notebook's word for it.
SELECT
    CASE
        WHEN applicant_income < 3000 THEN '1. Under 3,000'
        WHEN applicant_income < 5000 THEN '2. 3,000-4,999'
        WHEN applicant_income < 8000 THEN '3. 5,000-7,999'
        ELSE '4. 8,000+'
    END AS income_bracket,
    COUNT(*)                                                              AS applications,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY income_bracket
ORDER BY income_bracket;


-- ============================================================
-- 4. Family Size vs Approval Rate
-- ============================================================
-- Why: checks the engineered FamilySize feature against approval outcome --
-- Phase 5 found no statistically significant relationship; this query lets that
-- be verified directly against the stored data.
SELECT
    family_size,
    COUNT(*)                                                              AS applications,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY family_size
HAVING COUNT(*) >= 5   -- exclude tiny buckets that would be statistically meaningless
ORDER BY family_size;


-- ============================================================
-- 5. Top 10 Highest-Risk Applications (by Loan Burden Ratio, bad credit only)
-- ============================================================
-- Why: an operational query a risk team might actually run -- surfaces the
-- specific applications combining bad credit history with the highest debt burden,
-- for manual review rather than automated rejection.
SELECT
    loan_id,
    applicant_income,
    coapplicant_income,
    loan_amount,
    ROUND(loan_burden_ratio, 6) AS loan_burden_ratio,
    property_area,
    loan_status
FROM applications
WHERE credit_history = 0
ORDER BY loan_burden_ratio DESC
LIMIT 10;
