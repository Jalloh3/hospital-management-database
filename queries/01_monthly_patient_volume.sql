-- Q1. How many patients does the hospital see each month (inpatient and outpatient)?
-- Use: staffing and supply planning; spotting seasonal pressure.
SELECT m.month,
       COALESCE(i.admissions, 0)       AS admissions,
       COALESCE(o.outpatient_visits, 0) AS outpatient_visits,
       COALESCE(i.admissions, 0) + COALESCE(o.outpatient_visits, 0) AS total_encounters
FROM (
    SELECT DISTINCT DATE_FORMAT(visit_date, '%Y-%m') AS month FROM outpatient_visits
    UNION
    SELECT DISTINCT DATE_FORMAT(admitted_at, '%Y-%m') FROM admissions
) m
LEFT JOIN (SELECT DATE_FORMAT(admitted_at, '%Y-%m') AS month, COUNT(*) AS admissions
           FROM admissions GROUP BY DATE_FORMAT(admitted_at, '%Y-%m')) i ON i.month = m.month
LEFT JOIN (SELECT DATE_FORMAT(visit_date, '%Y-%m') AS month, COUNT(*) AS outpatient_visits
           FROM outpatient_visits GROUP BY DATE_FORMAT(visit_date, '%Y-%m')) o ON o.month = m.month
ORDER BY m.month;
