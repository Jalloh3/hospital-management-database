"""
Generate a reproducible SYNTHETIC dataset for the hospital database.

No real patient is represented. Names, dates and clinical events are drawn
from simple probability models so that the reporting queries show realistic
patterns (rainy-season malaria peak, paediatric and maternity case mix,
diagnosis-specific length of stay and mortality).

Outputs
    data/csv/<table>.csv   one CSV per table
    sql/02_seed.sql        INSERT statements for MySQL

Usage
    python scripts/generate_data.py            # default seed 42
    python scripts/generate_data.py --seed 7   # a different but reproducible dataset
"""
from __future__ import annotations

import argparse
import csv
import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = date(2024, 1, 1), date(2025, 12, 31)
SNAPSHOT = datetime(2025, 12, 31, 23, 59)  # "today" for the dataset: later discharges stay open

DISTRICTS = {  # the 16 districts of Sierra Leone, weighted towards the hospital's catchment area
    "Western Area Urban": 40, "Western Area Rural": 18, "Port Loko": 8, "Kambia": 4, "Karene": 2,
    "Bombali": 4, "Tonkolili": 4, "Moyamba": 4, "Bo": 4, "Kenema": 3, "Kono": 2, "Kailahun": 2,
    "Pujehun": 1, "Bonthe": 1, "Koinadugu": 1, "Falaba": 1,
}
FIRST_M = ["Mohamed", "Ibrahim", "Abdul", "Alhaji", "Sorie", "Foday", "Musa", "Saidu", "John", "Joseph",
           "Abubakar", "Alpha", "Osman", "Samuel", "Emmanuel", "Lamin", "Amadu", "Brima", "Daniel", "Kelvin"]
FIRST_F = ["Fatmata", "Aminata", "Mariama", "Isatu", "Hawa", "Kadiatu", "Adama", "Zainab", "Fatima", "Mary",
           "Christiana", "Jeneba", "Haja", "Marie", "Salamatu", "Ramatu", "Kumba", "Musu", "Sia", "Elizabeth"]
LAST = ["Kamara", "Sesay", "Koroma", "Bangura", "Conteh", "Turay", "Jalloh", "Kanu", "Mansaray", "Fofanah",
        "Barrie", "Bah", "Kargbo", "Sankoh", "Kallon", "Massaquoi", "Kabia", "Sillah", "Tarawally", "Johnson"]

DEPARTMENTS = [  # name, type
    ("Internal Medicine", "Inpatient"), ("Paediatrics", "Inpatient"), ("Obstetrics & Gynaecology", "Inpatient"),
    ("Surgery", "Inpatient"), ("Emergency", "Emergency"), ("Outpatient Department", "Outpatient"),
]
WARDS = [  # name, department, beds
    ("Male Medical Ward", "Internal Medicine", 20), ("Female Medical Ward", "Internal Medicine", 20),
    ("Paediatric Ward", "Paediatrics", 24), ("Nutrition Ward", "Paediatrics", 10),
    ("Maternity Ward", "Obstetrics & Gynaecology", 20), ("Surgical Ward", "Surgery", 14),
    ("Emergency Observation", "Emergency", 6),
]


@dataclass(frozen=True)
class Dx:
    code: str
    description: str
    category: str
    ward: str            # ward the condition is usually admitted to
    weight: float        # relative frequency among admissions
    los: tuple[float, float]  # length of stay in days: (mean, sd)
    mortality: float     # in-hospital death probability
    ages: tuple[int, int]
    female_only: bool = False
    rainy: float = 1.0   # multiplier applied June-September


DIAGNOSES = [
    Dx("B50.9", "Plasmodium falciparum malaria, unspecified", "Infectious", "Paediatric Ward", 14, (3.5, 1.5), .020, (0, 14), rainy=2.2),
    Dx("B54", "Malaria, unspecified", "Infectious", "Male Medical Ward", 8, (3.0, 1.2), .012, (15, 80), rainy=2.0),
    Dx("A09", "Diarrhoea and gastroenteritis of presumed infectious origin", "Infectious", "Paediatric Ward", 7, (2.5, 1.0), .010, (0, 10), rainy=1.4),
    Dx("J18.9", "Pneumonia, unspecified organism", "Respiratory", "Paediatric Ward", 8, (5.0, 2.0), .040, (0, 85)),
    Dx("E43", "Unspecified severe protein-energy malnutrition", "Nutritional", "Nutrition Ward", 4, (14.0, 5.0), .080, (0, 5), rainy=1.3),
    Dx("D64.9", "Anaemia, unspecified", "Blood", "Female Medical Ward", 4, (4.0, 1.5), .030, (0, 70)),
    Dx("A01.0", "Typhoid fever", "Infectious", "Male Medical Ward", 3, (6.0, 2.0), .015, (5, 60)),
    Dx("A15.0", "Tuberculosis of lung", "Infectious", "Male Medical Ward", 2, (12.0, 4.0), .060, (18, 75)),
    Dx("B20", "HIV disease", "Infectious", "Female Medical Ward", 2, (9.0, 3.0), .090, (18, 60)),
    Dx("I10", "Essential (primary) hypertension", "Cardiovascular", "Female Medical Ward", 4, (4.0, 1.5), .020, (35, 85)),
    Dx("I64", "Stroke, not specified as haemorrhage or infarction", "Cardiovascular", "Male Medical Ward", 2, (10.0, 4.0), .180, (40, 90)),
    Dx("I50.9", "Heart failure, unspecified", "Cardiovascular", "Female Medical Ward", 2, (8.0, 3.0), .110, (45, 90)),
    Dx("E11.9", "Type 2 diabetes mellitus without complications", "Endocrine", "Male Medical Ward", 2, (5.0, 2.0), .020, (30, 85)),
    Dx("O80", "Single spontaneous delivery", "Maternal", "Maternity Ward", 12, (1.5, 0.6), .0005, (15, 44), female_only=True),
    Dx("O82", "Single delivery by caesarean section", "Maternal", "Maternity Ward", 4, (4.0, 1.2), .004, (16, 44), female_only=True),
    Dx("O14.1", "Severe pre-eclampsia", "Maternal", "Maternity Ward", 1.5, (5.0, 2.0), .030, (15, 44), female_only=True),
    Dx("O72.1", "Other immediate postpartum haemorrhage", "Maternal", "Maternity Ward", 1, (3.0, 1.0), .040, (15, 44), female_only=True),
    Dx("K35.8", "Acute appendicitis, other and unspecified", "Surgical", "Surgical Ward", 2, (4.0, 1.5), .005, (8, 60)),
    Dx("K40.9", "Inguinal hernia without obstruction or gangrene", "Surgical", "Surgical Ward", 2, (2.5, 1.0), .002, (20, 80)),
    Dx("S72.0", "Fracture of neck of femur", "Injury", "Surgical Ward", 1, (12.0, 4.0), .030, (50, 95)),
    Dx("T14.9", "Injury, unspecified", "Injury", "Emergency Observation", 3, (1.0, 0.5), .010, (5, 70)),
    Dx("N39.0", "Urinary tract infection, site not specified", "Genitourinary", "Female Medical Ward", 2, (3.0, 1.0), .005, (15, 85)),
]
SECONDARY = ["D64.9", "E44.0", "B54", "I10", "N39.0"]  # common co-diagnoses
OPD_ONLY = [
    Dx("J06.9", "Acute upper respiratory infection, unspecified", "Respiratory", "", 10, (0, 0), 0, (0, 80)),
    Dx("E44.0", "Moderate protein-energy malnutrition", "Nutritional", "", 3, (0, 0), 0, (0, 5)),
    Dx("K29.7", "Gastritis, unspecified", "Digestive", "", 5, (0, 0), 0, (15, 80)),
    Dx("Z34.9", "Supervision of normal pregnancy, unspecified", "Maternal", "", 8, (0, 0), 0, (15, 44), female_only=True),
    Dx("Z00.1", "Routine child health examination", "Preventive", "", 6, (0, 0), 0, (0, 5)),
    Dx("L03.9", "Cellulitis, unspecified", "Skin", "", 2, (0, 0), 0, (5, 80)),
]


def season(d: date) -> bool:
    return 6 <= d.month <= 9


def rand_date(r: random.Random, a: date, b: date) -> date:
    return a + timedelta(days=r.randint(0, (b - a).days))


def age_on(dob: date, d: date) -> int:
    return d.year - dob.year - ((d.month, d.day) < (dob.month, dob.day))


def write_csv(name: str, header: list[str], rows: list[tuple]) -> None:
    path = ROOT / "data" / "csv" / f"{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def sql_value(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def inserts(table: str, header: list[str], rows: list[tuple], batch: int = 500) -> str:
    out = []
    for i in range(0, len(rows), batch):
        values = ",\n".join("(" + ", ".join(sql_value(v) for v in row) + ")" for row in rows[i:i + batch])
        out.append(f"INSERT INTO {table} ({', '.join(header)}) VALUES\n{values};")
    return "\n\n".join(out)


def main(seed: int) -> None:
    r = random.Random(seed)
    (ROOT / "data" / "csv").mkdir(parents=True, exist_ok=True)

    # --- reference data -------------------------------------------------
    departments = [(i + 1, n, t) for i, (n, t) in enumerate(DEPARTMENTS)]
    dept_id = {n: i for i, n, _ in departments}
    wards = [(i + 1, dept_id[d], n, b) for i, (n, d, b) in enumerate(WARDS)]
    ward_id = {n: i for i, _, n, _ in wards}
    ward_dept = {i: d for i, d, _, _ in wards}
    codes = sorted({(d.code, d.description, d.category) for d in DIAGNOSES + OPD_ONLY})
    dx_by_code = {d.code: d for d in DIAGNOSES + OPD_ONLY}

    staff, sid = [], 0
    roles = {"Inpatient": ["Specialist", "Medical Officer", "Medical Officer", "Clinical Officer", "Nurse", "Nurse", "Nurse"],
             "Emergency": ["Medical Officer", "Clinical Officer", "Nurse", "Nurse"],
             "Outpatient": ["Medical Officer", "Clinical Officer", "Clinical Officer", "Nurse", "Nurse"]}
    for d_id, d_name, d_type in departments:
        for role in roles[d_type] + (["Midwife"] * 4 if d_name.startswith("Obstetrics") else []):
            sid += 1
            female = r.random() < (0.85 if role in ("Nurse", "Midwife") else 0.35)
            staff.append((sid, r.choice(FIRST_F if female else FIRST_M), r.choice(LAST), role, d_id,
                          rand_date(r, date(2008, 1, 1), date(2023, 12, 31)).isoformat()))
    clinicians = {}
    for s in staff:
        if s[3] in ("Specialist", "Medical Officer", "Clinical Officer"):
            clinicians.setdefault(s[4], []).append(s[0])

    # --- patients -------------------------------------------------------
    patients, n_patients = [], 9000
    districts, dweights = list(DISTRICTS), list(DISTRICTS.values())
    for pid in range(1, n_patients + 1):
        sex = "F" if r.random() < 0.55 else "M"
        bucket = r.random()  # age structure skewed young, as in Sierra Leone
        age = r.randint(0, 4) if bucket < .22 else r.randint(5, 14) if bucket < .38 else r.randint(15, 44) if bucket < .80 else r.randint(45, 90)
        dob = date(2024, 1, 1) - timedelta(days=age * 365 + r.randint(0, 364))
        registered = rand_date(r, max(dob, date(2015, 1, 1)), date(2025, 12, 1))
        patients.append([pid, f"HN{pid:08d}", r.choice(FIRST_F if sex == "F" else FIRST_M), r.choice(LAST), sex,
                         dob.isoformat(), r.choices(districts, dweights)[0], registered.isoformat()])
    by_id = {p[0]: p for p in patients}

    # --- admissions -----------------------------------------------------
    admissions, adm_dx, aid = [], [], 0
    busy_until: dict[int, datetime] = {}  # a patient cannot have two overlapping admissions
    day = START
    while day <= END:
        for _ in range(r.randint(14, 22)):  # about 18 admissions a day
            weights = [d.weight * (d.rainy if season(day) else 1) for d in DIAGNOSES]
            dx = r.choices(DIAGNOSES, weights)[0]
            pool = [p for p in r.sample(patients, 60)
                    if dx.ages[0] <= age_on(date.fromisoformat(p[5]), day) <= dx.ages[1]
                    and (not dx.female_only or p[4] == "F")
                    and date.fromisoformat(p[7]) <= day
                    and busy_until.get(p[0], datetime.min) < datetime.combine(day, datetime.min.time())]
            if not pool:
                continue
            p = pool[0]
            ward = dx.ward
            if ward == "Paediatric Ward" and age_on(date.fromisoformat(p[5]), day) >= 15:
                ward = "Male Medical Ward" if p[4] == "M" else "Female Medical Ward"
            if ward in ("Male Medical Ward", "Female Medical Ward") and age_on(date.fromisoformat(p[5]), day) < 15:
                ward = "Paediatric Ward"
            if ward in ("Male Medical Ward", "Female Medical Ward"):
                ward = "Male Medical Ward" if p[4] == "M" else "Female Medical Ward"
            w_id = ward_id[ward]
            aid += 1
            admitted = datetime.combine(day, datetime.min.time()) + timedelta(minutes=r.randint(0, 1439))
            los = max(0.15, r.gauss(*dx.los))
            discharged = admitted + timedelta(hours=los * 24)
            atype = ("Elective" if dx.code in ("K40.9", "O82") and r.random() < .6 else
                     "Referral" if r.random() < .18 else "Emergency")
            busy_until[p[0]] = discharged
            if discharged > SNAPSHOT:
                discharged_s, outcome = None, None
            else:
                u = r.random()
                outcome = ("Died" if u < dx.mortality else "Referred out" if u < dx.mortality + .03
                           else "Left against advice" if u < dx.mortality + .05 else "Recovered")
                discharged_s = discharged.strftime("%Y-%m-%d %H:%M:%S")
            admissions.append((aid, p[0], w_id, r.choice(clinicians[ward_dept[w_id]]), atype,
                               admitted.strftime("%Y-%m-%d %H:%M:%S"), discharged_s, outcome))
            adm_dx.append((aid, dx.code, 1))
            if r.random() < .25:
                extra = r.choice([c for c in SECONDARY if c != dx.code])
                if not dx_by_code[extra].female_only or p[4] == "F":
                    adm_dx.append((aid, extra, 0))
        day += timedelta(days=1)

    # --- outpatient visits ------------------------------------------------
    opd, vid = [], 0
    opd_dept = dept_id["Outpatient Department"]
    all_dx = DIAGNOSES + OPD_ONLY
    day = START
    while day <= END:
        if day.weekday() < 6:  # OPD runs Monday-Saturday
            for _ in range(r.randint(35, 55)):  # about 45 outpatient visits a day
                weights = [(d.weight * (d.rainy if season(day) else 1)) for d in all_dx]
                dx = r.choices(all_dx, weights)[0]
                cands = [p for p in r.sample(patients, 40)
                         if dx.ages[0] <= age_on(date.fromisoformat(p[5]), day) <= dx.ages[1]
                         and (not dx.female_only or p[4] == "F") and date.fromisoformat(p[7]) <= day]
                if not cands:
                    continue
                vid += 1
                opd.append((vid, cands[0][0], opd_dept, r.choice(clinicians[opd_dept]), day.isoformat(),
                            "Follow-up" if r.random() < .3 else "New", dx.code))
        day += timedelta(days=1)

    tables = [
        ("departments", ["department_id", "name", "department_type"], departments),
        ("wards", ["ward_id", "department_id", "name", "bed_count"], wards),
        ("icd10_codes", ["icd10_code", "description", "category"], codes),
        ("staff", ["staff_id", "first_name", "last_name", "role", "department_id", "hire_date"], staff),
        ("patients", ["patient_id", "patient_code", "first_name", "last_name", "sex", "date_of_birth", "district", "registered_on"],
         [tuple(p) for p in patients]),
        ("admissions", ["admission_id", "patient_id", "ward_id", "attending_staff_id", "admission_type", "admitted_at",
                        "discharged_at", "discharge_outcome"], admissions),
        ("admission_diagnoses", ["admission_id", "icd10_code", "is_primary"], adm_dx),
        ("outpatient_visits", ["visit_id", "patient_id", "department_id", "staff_id", "visit_date", "visit_type", "icd10_code"], opd),
    ]
    parts = ["-- =====================================================================",
             "-- Hospital Management Database: SYNTHETIC seed data",
             f"-- Generated by scripts/generate_data.py --seed {seed}. No real patients.",
             "-- =====================================================================",
             "USE hospital_db;", "SET FOREIGN_KEY_CHECKS = 0;", ""]
    for name, header, rows in tables:
        write_csv(name, header, rows)
        parts += [f"-- {name}: {len(rows):,} rows", inserts(name, header, rows), ""]
        print(f"{name:<22}{len(rows):>8,} rows")
    parts += ["SET FOREIGN_KEY_CHECKS = 1;", ""]
    (ROOT / "sql" / "02_seed.sql").write_text("\n".join(parts), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=42)
    main(ap.parse_args().seed)
