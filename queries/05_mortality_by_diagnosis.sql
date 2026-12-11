-- Q5. Which conditions carry the highest in-hospital mortality (case fatality rate)?
-- Only diagnoses with at least 30 completed admissions, to avoid unstable rates.
SELECT primary_icd10,
       primary_diagnosis,
       SUM(discharged_at IS NOT NULL)                              AS completed_admissions,
       SUM(discharge_outcome = 'Died')                             AS deaths,
       ROUND(100 * SUM(discharge_outcome = 'Died')
                 / SUM(discharged_at IS NOT NULL), 1)              AS case_fatality_pct
FROM v_admission_details
GROUP BY primary_icd10, primary_diagnosis
HAVING SUM(discharged_at IS NOT NULL) >= 30
ORDER BY case_fatality_pct DESC
LIMIT 10;
