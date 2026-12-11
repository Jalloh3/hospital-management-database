-- Q11. How is inpatient workload shared between clinicians?
-- Ranks clinicians within their department by number of admissions handled.
SELECT d.name                                                       AS department,
       CONCAT(s.first_name, ' ', s.last_name)                       AS clinician,
       s.role,
       COUNT(*)                                                    AS admissions,
       RANK() OVER (PARTITION BY d.name ORDER BY COUNT(*) DESC)    AS rank_in_department
FROM admissions a
JOIN staff s       ON s.staff_id = a.attending_staff_id
JOIN departments d ON d.department_id = s.department_id
GROUP BY d.name, s.staff_id, s.first_name, s.last_name, s.role
ORDER BY department, rank_in_department;
