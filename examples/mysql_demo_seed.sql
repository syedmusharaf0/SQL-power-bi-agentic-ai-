CREATE DATABASE IF NOT EXISTS enterprise_demo;
USE enterprise_demo;

CREATE TABLE IF NOT EXISTS job_master (
    job_no VARCHAR(30) PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL
);

CREATE TABLE IF NOT EXISTS job_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    job_no VARCHAR(30) NOT NULL,
    job_head VARCHAR(200),
    qty DECIMAL(18, 3) NOT NULL DEFAULT 0,
    rate DECIMAL(18, 3) NOT NULL DEFAULT 0,
    acc_amt DECIMAL(18, 3) NOT NULL DEFAULT 0,
    vr_date DATE,
    INDEX idx_job_data_job_no (job_no),
    CONSTRAINT fk_job_data_master FOREIGN KEY (job_no) REFERENCES job_master(job_no)
);

INSERT INTO job_master (job_no, project_name) VALUES
    ('1001', 'Alpha Tower'),
    ('1002', 'Beta Mall'),
    ('1003', 'Gamma Hospital')
ON DUPLICATE KEY UPDATE project_name = VALUES(project_name);

INSERT INTO job_data (job_no, job_head, qty, rate, acc_amt, vr_date) VALUES
    ('1001', 'Concrete', 10, 500, 5000, '2026-12-01'),
    ('1001', 'Steel', 5, 1200, 6000, '2026-12-02'),
    ('1002', 'Concrete', 8, 500, 4000, '2026-12-01'),
    ('1003', 'MEP', 3, 2500, 7500, '2026-12-03');

CREATE OR REPLACE VIEW vw_project_cost AS
SELECT
    j.job_no,
    m.project_name,
    SUM(j.acc_amt) AS total_job_cost
FROM job_data AS j
JOIN job_master AS m ON m.job_no = j.job_no
GROUP BY j.job_no, m.project_name;
