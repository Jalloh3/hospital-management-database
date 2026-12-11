-- Q2. What were the ten most common reasons for admission in 2025?
-- Use: prioritising drugs, supplies and clinical training.
SELECT primary_icd10,
       primary_diagnosis,
       COUNT(*)                                                    AS admissions,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)             AS share_pct
FROM v_admission_details
WHERE admitted_at >= '2025-01-01' AND admitted_at < '2026-01-01'
GROUP BY primary_icd10, primary_diagnosis
ORDER BY admissions DESC
LIMIT 10;
