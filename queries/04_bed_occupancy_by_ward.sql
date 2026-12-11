-- Q4. How full is each ward? Bed occupancy rate for 2024-2025.
-- Occupancy = bed-days used / (beds x days in period). Patients still on the ward
-- on 31 Dec 2025 are counted up to that date.
SELECT w.name                                                       AS ward,
       w.bed_count,
       ROUND(SUM(TIMESTAMPDIFF(MINUTE, a.admitted_at,
                 COALESCE(a.discharged_at, '2025-12-31 23:59:00'))) / 1440, 0) AS bed_days_used,
       ROUND(100 * SUM(TIMESTAMPDIFF(MINUTE, a.admitted_at,
                 COALESCE(a.discharged_at, '2025-12-31 23:59:00'))) / 1440
                 / (w.bed_count * 731), 1)                         AS occupancy_pct
FROM wards w
JOIN admissions a ON a.ward_id = w.ward_id
GROUP BY w.ward_id, w.name, w.bed_count
ORDER BY occupancy_pct DESC;
