-- Q10. Maternity: deliveries, caesarean-section rate and major complications by year.
SELECT YEAR(admitted_at)                                            AS year,
       SUM(primary_icd10 IN ('O80', 'O82'))                        AS deliveries,
       ROUND(100 * SUM(primary_icd10 = 'O82')
                 / NULLIF(SUM(primary_icd10 IN ('O80', 'O82')), 0), 1) AS caesarean_rate_pct,
       SUM(primary_icd10 = 'O14.1')                                AS severe_pre_eclampsia,
       SUM(primary_icd10 = 'O72.1')                                AS postpartum_haemorrhage,
       SUM(discharge_outcome = 'Died')                             AS maternal_deaths
FROM v_admission_details
WHERE department = 'Obstetrics & Gynaecology'
GROUP BY YEAR(admitted_at)
ORDER BY year;
