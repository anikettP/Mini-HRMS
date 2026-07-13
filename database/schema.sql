-- ========================================================
-- MINI HR MANAGEMENT SYSTEM (HRMS) SCHEMA
-- Author: Senior DB Developer Baseline
-- Database: PostgreSQL
-- ========================================================

-- Drop tables in reverse order of dependencies to avoid foreign key violations if re-running
DROP VIEW IF EXISTS v_department_salary_rank;
DROP VIEW IF EXISTS v_employee_comprehensive_report;
DROP TABLE IF EXISTS payroll;
DROP TABLE IF EXISTS leaves;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS designations;
DROP TABLE IF EXISTS departments;

-- 1. DEPARTMENT TABLE
CREATE TABLE departments (
    dept_id SERIAL PRIMARY KEY,
    dept_name VARCHAR(100) UNIQUE NOT NULL,
    location VARCHAR(100) NOT NULL
);

-- 2. DESIGNATION TABLE
CREATE TABLE designations (
    desg_id SERIAL PRIMARY KEY,
    desg_name VARCHAR(100) NOT NULL,
    dept_id INT NOT NULL,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE CASCADE,
    CONSTRAINT unique_desg_per_dept UNIQUE (desg_name, dept_id)
);

-- 3. EMPLOYEE TABLE
CREATE TABLE employees (
    emp_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    hire_date DATE NOT NULL DEFAULT CURRENT_DATE,
    desg_id INT,
    status VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Inactive', 'Terminated')),
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL, -- Storing plain-text/hashed values for application authentication
    role VARCHAR(20) DEFAULT 'HR' CHECK (role IN ('Admin', 'HR', 'Employee')),
    FOREIGN KEY (desg_id) REFERENCES designations(desg_id) ON DELETE SET NULL
);

-- 4. ATTENDANCE TABLE
CREATE TABLE attendance (
    attendance_id SERIAL PRIMARY KEY,
    emp_id INT NOT NULL,
    work_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(20) NOT NULL CHECK (status IN ('Present', 'Absent', 'Work From Home', 'Half Day')),
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE,
    CONSTRAINT unique_emp_attendance_date UNIQUE (emp_id, work_date)
);

-- 5. LEAVE TABLE
CREATE TABLE leaves (
    leave_id SERIAL PRIMARY KEY,
    emp_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    leave_type VARCHAR(30) NOT NULL CHECK (leave_type IN ('Casual', 'Sick', 'Earned', 'Maternity', 'Paternity', 'Compensatory Off')),
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'Approved', 'Rejected')),
    reason TEXT NOT NULL,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE,
    CONSTRAINT check_leave_dates CHECK (end_date >= start_date)
);

-- 6. PAYROLL TABLE
CREATE TABLE payroll (
    payroll_id SERIAL PRIMARY KEY,
    emp_id INT NOT NULL,
    pay_period_month INT NOT NULL CHECK (pay_period_month BETWEEN 1 AND 12),
    pay_period_year INT NOT NULL CHECK (pay_period_year >= 2020),
    basic_salary NUMERIC(12, 2) NOT NULL CHECK (basic_salary >= 0),
    bonus NUMERIC(12, 2) DEFAULT 0.00 CHECK (bonus >= 0),
    tax NUMERIC(12, 2) DEFAULT 0.00 CHECK (tax >= 0),
    net_salary NUMERIC(12, 2) GENERATED ALWAYS AS (basic_salary + bonus - tax) STORED,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE,
    CONSTRAINT unique_payroll_period UNIQUE (emp_id, pay_period_month, pay_period_year)
);

-- ========================================================
-- ADVANCED DATABASE VIEWS FOR COMPREHENSIVE REPORTING
-- ========================================================

-- REPORT VIEW 1: Comprehensive Employee Insights (Combines Joins, Left Joins, and Case Calculations)
CREATE OR REPLACE VIEW v_employee_comprehensive_report AS
SELECT 
    e.emp_id,
    CONCAT(e.first_name, ' ', e.last_name) AS full_name,
    e.email,
    d.dept_name,
    dg.desg_name,
    e.status,
    COALESCE(att.days_present, 0) AS total_days_present,
    COALESCE(lv.approved_leaves, 0) AS total_leaves_taken,
    CASE 
        WHEN COALESCE(att.days_present, 0) >= 15 THEN 'High Attendance'
        WHEN COALESCE(att.days_present, 0) BETWEEN 5 AND 14 THEN 'Standard Attendance'
        ELSE 'Needs Attention / New Joiner'
    END AS attendance_tier
FROM employees e
LEFT JOIN designations dg ON e.desg_id = dg.desg_id
LEFT JOIN departments d ON dg.dept_id = d.dept_id
LEFT JOIN (
    SELECT emp_id, COUNT(*) AS days_present 
    FROM attendance 
    WHERE status IN ('Present', 'Work From Home')
    GROUP BY emp_id
) att ON e.emp_id = att.emp_id
LEFT JOIN (
    SELECT emp_id, COUNT(*) AS approved_leaves 
    FROM leaves 
    WHERE status = 'Approved'
    GROUP BY emp_id
) lv ON e.emp_id = lv.emp_id
ORDER BY e.emp_id;

-- REPORT VIEW 2: Department Salary Rankings (Uses CTE, Group By, Having, and Window Rank Functions)
CREATE OR REPLACE VIEW v_department_salary_rank AS
WITH dept_payroll_summary AS (
    SELECT 
        d.dept_id,
        d.dept_name,
        COUNT(DISTINCT e.emp_id) AS active_employee_count,
        SUM(p.net_salary) AS total_department_payout,
        AVG(p.net_salary) AS average_net_salary
    FROM departments d
    JOIN designations dg ON d.dept_id = dg.dept_id
    JOIN employees e ON dg.desg_id = e.desg_id
    JOIN payroll p ON e.emp_id = p.emp_id
    GROUP BY d.dept_id, d.dept_name
    HAVING COUNT(DISTINCT e.emp_id) > 0
)
SELECT 
    dept_id,
    dept_name,
    active_employee_count,
    ROUND(total_department_payout, 2) AS total_payout,
    ROUND(average_net_salary, 2) AS avg_salary,
    RANK() OVER (ORDER BY average_net_salary DESC) AS salary_budget_rank
FROM dept_payroll_summary
ORDER BY salary_budget_rank;