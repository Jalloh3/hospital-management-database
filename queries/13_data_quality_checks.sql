-- Q13. Data quality checks. Every count should be 0.
SELECT 'Admissions without exactly one primary diagnosis' AS check_name, COUNT(*) AS problems
FROM (SELECT a.admission_id FROM admissions a
      LEFT JOIN admission_diagnoses d ON d.admission_id = a.admission_id AND d.is_primary = 1
      GROUP BY a.admission_id HAVING COUNT(d.icd10_code) <> 1) x
UNION ALL
SELECT 'Discharge before admission', COUNT(*) FROM admissions WHERE discharged_at < admitted_at
UNION ALL
SELECT 'Overlapping admissions for the same patient', COUNT(*)
FROM admissions a JOIN admissions b
  ON a.patient_id = b.patient_id AND a.admission_id < b.admission_id
 AND b.admitted_at < COALESCE(a.discharged_at, '9999-12-31') AND a.admitted_at < COALESCE(b.discharged_at, '9999-12-31')
UNION ALL
SELECT 'Male patients with a maternal diagnosis', COUNT(*)
FROM admission_diagnoses d JOIN admissions a ON a.admission_id = d.admission_id
JOIN patients p ON p.patient_id = a.patient_id JOIN icd10_codes c ON c.icd10_code = d.icd10_code
WHERE p.sex = 'M' AND c.category = 'Maternal'
UNION ALL
SELECT 'Admissions before the patient was born', COUNT(*)
FROM admissions a JOIN patients p ON p.patient_id = a.patient_id WHERE a.admitted_at < p.date_of_birth;
