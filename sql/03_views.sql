-- =====================================================================
-- Reporting views
-- Reusable building blocks for the analytical queries and dashboards.
-- =====================================================================
USE hospital_db;

-- One row per admission with patient, ward, department, primary diagnosis,
-- age at admission and length of stay (LOS) in days.
CREATE OR REPLACE VIEW v_admission_details AS
SELECT
    a.admission_id,
    a.patient_id,
    p.sex,
    TIMESTAMPDIFF(YEAR, p.date_of_birth, a.admitted_at)              AS age_years,
    CASE
        WHEN TIMESTAMPDIFF(YEAR, p.date_of_birth, a.admitted_at) < 5  THEN '0-4'
        WHEN TIMESTAMPDIFF(YEAR, p.date_of_birth, a.admitted_at) < 15 THEN '5-14'
        WHEN TIMESTAMPDIFF(YEAR, p.date_of_birth, a.admitted_at) < 45 THEN '15-44'
        WHEN TIMESTAMPDIFF(YEAR, p.date_of_birth, a.admitted_at) < 65 THEN '45-64'
        ELSE '65+'
    END                                                              AS age_group,
    p.district,
    w.name                                                           AS ward,
    d.name                                                           AS department,
    a.admission_type,
    a.admitted_at,
    a.discharged_at,
    a.discharge_outcome,
    dx.icd10_code                                                    AS primary_icd10,
    c.description                                                    AS primary_diagnosis,
    c.category                                                       AS diagnosis_category,
    ROUND(TIMESTAMPDIFF(MINUTE, a.admitted_at, a.discharged_at) / 1440, 2) AS los_days
FROM admissions a
JOIN patients            p  ON p.patient_id   = a.patient_id
JOIN wards               w  ON w.ward_id      = a.ward_id
JOIN departments         d  ON d.department_id = w.department_id
JOIN admission_diagnoses dx ON dx.admission_id = a.admission_id AND dx.is_primary = 1
JOIN icd10_codes         c  ON c.icd10_code   = dx.icd10_code;

-- Monthly inpatient activity: admissions, discharges, deaths, average LOS.
CREATE OR REPLACE VIEW v_monthly_inpatient_summary AS
SELECT
    DATE_FORMAT(admitted_at, '%Y-%m')                                AS month,
    COUNT(*)                                                         AS admissions,
    SUM(discharged_at IS NOT NULL)                                   AS discharges,
    SUM(discharge_outcome = 'Died')                                  AS deaths,
    ROUND(100 * SUM(discharge_outcome = 'Died') / NULLIF(SUM(discharged_at IS NOT NULL), 0), 2) AS mortality_rate_pct,
    ROUND(AVG(los_days), 2)                                          AS avg_los_days
FROM v_admission_details
GROUP BY DATE_FORMAT(admitted_at, '%Y-%m');
