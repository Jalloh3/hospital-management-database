# Q5. Which conditions carry the highest in-hospital mortality (case fatality rate)?

Query: [`queries/05_mortality_by_diagnosis.sql`](../queries/05_mortality_by_diagnosis.sql)

| primary_icd10 | primary_diagnosis | completed_admissions | deaths | case_fatality_pct |
|---|---|---|---|---|
| I64 | Stroke, not specified as haemorrhage or infarction | 258 | 46 | 17.8 |
| I50.9 | Heart failure, unspecified | 250 | 25 | 10.0 |
| B20 | HIV disease | 295 | 26 | 8.8 |
| E43 | Unspecified severe protein-energy malnutrition | 571 | 49 | 8.6 |
| A15.0 | Tuberculosis of lung | 274 | 20 | 7.3 |
| J18.9 | Pneumonia, unspecified organism | 1076 | 43 | 4.0 |
| S72.0 | Fracture of neck of femur | 146 | 5 | 3.4 |
| D64.9 | Anaemia, unspecified | 556 | 18 | 3.2 |
| O14.1 | Severe pre-eclampsia | 191 | 4 | 2.1 |
| O72.1 | Other immediate postpartum haemorrhage | 108 | 2 | 1.9 |
