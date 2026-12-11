-- =====================================================================
-- Hospital Management Database: schema
-- MySQL 8.0+  |  InnoDB  |  utf8mb4
--
-- A normalised (3NF) relational model for a general hospital:
-- patients, departments, wards, staff, inpatient admissions with
-- ICD-10 coded diagnoses, and outpatient visits.
-- All data loaded by 02_seed.sql is SYNTHETIC (see README).
-- =====================================================================

DROP DATABASE IF EXISTS hospital_db;
CREATE DATABASE hospital_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hospital_db;

-- ---------------------------------------------------------------------
-- Reference tables
-- ---------------------------------------------------------------------

CREATE TABLE departments (
    department_id   INT          NOT NULL AUTO_INCREMENT,
    name            VARCHAR(60)  NOT NULL,
    department_type VARCHAR(20)  NOT NULL,
    PRIMARY KEY (department_id),
    CONSTRAINT uq_departments_name UNIQUE (name),
    CONSTRAINT ck_departments_type CHECK (department_type IN ('Inpatient', 'Outpatient', 'Emergency'))
) ENGINE = InnoDB;

CREATE TABLE wards (
    ward_id       INT          NOT NULL AUTO_INCREMENT,
    department_id INT          NOT NULL,
    name          VARCHAR(60)  NOT NULL,
    bed_count     INT          NOT NULL,
    PRIMARY KEY (ward_id),
    CONSTRAINT uq_wards_name UNIQUE (name),
    CONSTRAINT fk_wards_department FOREIGN KEY (department_id) REFERENCES departments (department_id),
    CONSTRAINT ck_wards_beds CHECK (bed_count > 0)
) ENGINE = InnoDB;

CREATE TABLE icd10_codes (
    icd10_code  VARCHAR(7)   NOT NULL,
    description VARCHAR(120) NOT NULL,
    category    VARCHAR(40)  NOT NULL,
    PRIMARY KEY (icd10_code)
) ENGINE = InnoDB;

CREATE TABLE staff (
    staff_id      INT          NOT NULL AUTO_INCREMENT,
    first_name    VARCHAR(40)  NOT NULL,
    last_name     VARCHAR(40)  NOT NULL,
    role          VARCHAR(30)  NOT NULL,
    department_id INT          NOT NULL,
    hire_date     DATE         NOT NULL,
    PRIMARY KEY (staff_id),
    CONSTRAINT fk_staff_department FOREIGN KEY (department_id) REFERENCES departments (department_id),
    CONSTRAINT ck_staff_role CHECK (role IN ('Medical Officer', 'Specialist', 'Clinical Officer', 'Nurse', 'Midwife'))
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Core tables
-- ---------------------------------------------------------------------

CREATE TABLE patients (
    patient_id    INT          NOT NULL AUTO_INCREMENT,
    patient_code  CHAR(10)     NOT NULL,              -- hospital number shown on the patient card
    first_name    VARCHAR(40)  NOT NULL,
    last_name     VARCHAR(40)  NOT NULL,
    sex           CHAR(1)      NOT NULL,
    date_of_birth DATE         NOT NULL,
    district      VARCHAR(40)  NOT NULL,
    registered_on DATE         NOT NULL,
    PRIMARY KEY (patient_id),
    CONSTRAINT uq_patients_code UNIQUE (patient_code),
    CONSTRAINT ck_patients_sex CHECK (sex IN ('M', 'F'))
) ENGINE = InnoDB;

CREATE TABLE admissions (
    admission_id       INT          NOT NULL AUTO_INCREMENT,
    patient_id         INT          NOT NULL,
    ward_id            INT          NOT NULL,
    attending_staff_id INT          NOT NULL,
    admission_type     VARCHAR(10)  NOT NULL,
    admitted_at        DATETIME     NOT NULL,
    discharged_at      DATETIME     NULL,                -- NULL while the patient is still on the ward
    discharge_outcome  VARCHAR(20)  NULL,
    PRIMARY KEY (admission_id),
    CONSTRAINT fk_adm_patient FOREIGN KEY (patient_id)         REFERENCES patients (patient_id),
    CONSTRAINT fk_adm_ward    FOREIGN KEY (ward_id)            REFERENCES wards (ward_id),
    CONSTRAINT fk_adm_staff   FOREIGN KEY (attending_staff_id) REFERENCES staff (staff_id),
    CONSTRAINT ck_adm_type    CHECK (admission_type IN ('Emergency', 'Elective', 'Referral')),
    CONSTRAINT ck_adm_outcome CHECK (discharge_outcome IN ('Recovered', 'Referred out', 'Left against advice', 'Died')),
    CONSTRAINT ck_adm_dates   CHECK (discharged_at IS NULL OR discharged_at >= admitted_at),
    CONSTRAINT ck_adm_closed  CHECK ((discharged_at IS NULL) = (discharge_outcome IS NULL))
) ENGINE = InnoDB;

CREATE TABLE admission_diagnoses (
    admission_id INT         NOT NULL,
    icd10_code   VARCHAR(7)  NOT NULL,
    is_primary   TINYINT     NOT NULL DEFAULT 0,
    PRIMARY KEY (admission_id, icd10_code),
    CONSTRAINT fk_dx_admission FOREIGN KEY (admission_id) REFERENCES admissions (admission_id) ON DELETE CASCADE,
    CONSTRAINT fk_dx_code      FOREIGN KEY (icd10_code)   REFERENCES icd10_codes (icd10_code),
    CONSTRAINT ck_dx_primary   CHECK (is_primary IN (0, 1))
) ENGINE = InnoDB;

CREATE TABLE outpatient_visits (
    visit_id      INT          NOT NULL AUTO_INCREMENT,
    patient_id    INT          NOT NULL,
    department_id INT          NOT NULL,
    staff_id      INT          NOT NULL,
    visit_date    DATE         NOT NULL,
    visit_type    VARCHAR(10)  NOT NULL,
    icd10_code    VARCHAR(7)   NOT NULL,
    PRIMARY KEY (visit_id),
    CONSTRAINT fk_opd_patient    FOREIGN KEY (patient_id)    REFERENCES patients (patient_id),
    CONSTRAINT fk_opd_department FOREIGN KEY (department_id) REFERENCES departments (department_id),
    CONSTRAINT fk_opd_staff      FOREIGN KEY (staff_id)      REFERENCES staff (staff_id),
    CONSTRAINT fk_opd_code       FOREIGN KEY (icd10_code)    REFERENCES icd10_codes (icd10_code),
    CONSTRAINT ck_opd_type       CHECK (visit_type IN ('New', 'Follow-up'))
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Indexes for the reporting queries (date ranges and joins)
-- ---------------------------------------------------------------------

CREATE INDEX ix_adm_admitted   ON admissions (admitted_at);
CREATE INDEX ix_adm_patient    ON admissions (patient_id);
CREATE INDEX ix_adm_ward       ON admissions (ward_id);
CREATE INDEX ix_dx_code        ON admission_diagnoses (icd10_code);
CREATE INDEX ix_opd_date       ON outpatient_visits (visit_date);
CREATE INDEX ix_opd_patient    ON outpatient_visits (patient_id);
CREATE INDEX ix_patients_dist  ON patients (district);
