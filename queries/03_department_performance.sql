-- Q3. How does each department perform on volume, length of stay and mortality?
-- Use: comparing departments; mortality is per completed (discharged) admission.
SELECT department,
       COUNT(*)                                                    AS admissions,
       ROUND(AVG(los_days), 1)                                     AS avg_los_days,
       SUM(discharge_outcome = 'Died')                             AS deaths,
       ROUND(100 * SUM(discharge_outcome = 'Died')
                 / NULLIF(SUM(discharged_at IS NOT NULL), 0), 2)   AS mortality_rate_pct,
       ROUND(100 * SUM(discharge_outcome = 'Left against advice')
                 / NULLIF(SUM(discharged_at IS NOT NULL), 0), 2)   AS left_against_advice_pct
FROM v_admission_details
GROUP BY department
ORDER BY admissions DESC;
