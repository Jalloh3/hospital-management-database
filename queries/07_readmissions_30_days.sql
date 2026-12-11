-- Q7. Which patients came back within 30 days of discharge?
-- A common quality indicator: early readmissions can signal incomplete treatment.
WITH ordered AS (
    SELECT patient_id,
           admission_id,
           primary_diagnosis,
           discharged_at,
           LEAD(admitted_at)       OVER (PARTITION BY patient_id ORDER BY admitted_at) AS next_admitted_at,
           LEAD(primary_diagnosis) OVER (PARTITION BY patient_id ORDER BY admitted_at) AS next_diagnosis
    FROM v_admission_details
)
SELECT COUNT(*)                                                     AS readmissions_within_30_days,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM admissions WHERE discharged_at IS NOT NULL), 2) AS readmission_rate_pct
FROM ordered
WHERE discharged_at IS NOT NULL
  AND next_admitted_at IS NOT NULL
  AND TIMESTAMPDIFF(DAY, discharged_at, next_admitted_at) <= 30;
