-- Q9. Severe acute malnutrition in children under five: volume, stay and outcome by year.
SELECT YEAR(admitted_at)                                            AS year,
       COUNT(*)                                                    AS sam_admissions,
       ROUND(AVG(los_days), 1)                                     AS avg_los_days,
       SUM(discharge_outcome = 'Died')                             AS deaths,
       ROUND(100 * SUM(discharge_outcome = 'Died')
                 / NULLIF(SUM(discharged_at IS NOT NULL), 0), 1)   AS case_fatality_pct,
       SUM(discharge_outcome = 'Left against advice')              AS left_against_advice
FROM v_admission_details
WHERE primary_icd10 = 'E43' AND age_years < 5
GROUP BY YEAR(admitted_at)
ORDER BY year;
