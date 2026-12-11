-- Q12. Which stays were unusually long for their diagnosis (top 5% within each diagnosis)?
-- Use: clinical audit of delayed discharges.
WITH ranked AS (
    SELECT admission_id,
           primary_diagnosis,
           ward,
           los_days,
           PERCENT_RANK() OVER (PARTITION BY primary_icd10 ORDER BY los_days) AS los_percentile
    FROM v_admission_details
    WHERE discharged_at IS NOT NULL
)
SELECT primary_diagnosis,
       COUNT(*)                                                    AS long_stays,
       ROUND(MIN(los_days), 1)                                     AS threshold_days,
       ROUND(MAX(los_days), 1)                                     AS longest_days
FROM ranked
WHERE los_percentile >= 0.95
GROUP BY primary_diagnosis
ORDER BY long_stays DESC
LIMIT 10;
