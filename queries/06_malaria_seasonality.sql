-- Q6. Is there a rainy-season malaria peak? Malaria admissions by calendar month.
-- Sierra Leone's main rainy season runs roughly June to September.
SELECT MONTH(admitted_at)                                           AS month_number,
       CASE WHEN MONTH(admitted_at) BETWEEN 6 AND 9 THEN 'Rainy' ELSE 'Dry' END AS season,
       COUNT(*)                                                    AS malaria_admissions,
       ROUND(COUNT(*) / 2, 1)                                      AS avg_per_year
FROM v_admission_details
WHERE primary_icd10 IN ('B50.9', 'B54')
GROUP BY month_number, season
ORDER BY month_number;
