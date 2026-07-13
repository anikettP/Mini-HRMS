-- ========================================================
-- INITIAL SEED DATA FOR HRMS - INDIA LOCALIZED
-- ========================================================

-- Insert Core Corporate Departments (Indian Office Locations)
INSERT INTO departments (dept_name, location) VALUES
('Human Resources', 'Head Office - Bengaluru, Karnataka'),
('Engineering', 'Tech Park - Pune, Maharashtra'),
('Sales & Marketing', 'Commercial Hub - Mumbai, Maharashtra'),
('Finance & Accounts', 'Corporate Tower - Hyderabad, Telangana'),
('Operations', 'Regional Office - Delhi NCR');

-- Insert Corporate Strategic Role Designations
INSERT INTO designations (desg_name, dept_id) VALUES
('HR Manager', 1),
('HR Executive', 1),
('Senior Software Engineer', 2),
('Junior Software Developer', 2),
('Regional Sales Manager', 3),
('Finance Controller', 4),
('Operations Lead', 5);

-- Insert Default Profiles (Use 'admin' profile to log into system)
-- Passwords are plain-text for demo. Hash in production.
INSERT INTO employees (first_name, last_name, email, phone, hire_date, desg_id, status, username, password, role) VALUES
('Priya',      'Sharma',     'priya.sharma@hrms.in',    '+91-98200-11234', '2021-06-15', 1, 'Active', 'admin',        'admin123',    'Admin'),
('Rahul',      'Verma',      'rahul.verma@hrms.in',     '+91-97300-22345', '2022-08-01', 3, 'Active', 'rahuldev',     'password123', 'Employee'),
('Ananya',     'Krishnan',   'ananya.k@hrms.in',        '+91-96100-33456', '2023-03-10', 4, 'Active', 'ananyadev',    'password123', 'Employee'),
('Karan',      'Mehta',      'karan.mehta@hrms.in',     '+91-99900-44567', '2022-11-20', 5, 'Active', 'karansales',   'password123', 'Employee'),
('Divya',      'Nair',       'divya.nair@hrms.in',      '+91-95500-55678', '2023-07-01', 6, 'Active', 'divyafin',     'password123', 'Employee'),
('Arjun',      'Patel',      'arjun.patel@hrms.in',     '+91-98700-66789', '2024-01-15', 7, 'Active', 'arjunops',     'password123', 'Employee');

-- Insert Mock Operational Monthly Attendance Logs
INSERT INTO attendance (emp_id, work_date, status) VALUES
(1, CURRENT_DATE, 'Present'),
(2, CURRENT_DATE, 'Work From Home'),
(3, CURRENT_DATE, 'Half Day'),
(4, CURRENT_DATE, 'Present'),
(5, CURRENT_DATE, 'Absent'),
(6, CURRENT_DATE, 'Work From Home'),
(1, CURRENT_DATE - INTERVAL '1 day', 'Present'),
(2, CURRENT_DATE - INTERVAL '1 day', 'Present'),
(3, CURRENT_DATE - INTERVAL '1 day', 'Present'),
(4, CURRENT_DATE - INTERVAL '1 day', 'Work From Home'),
(5, CURRENT_DATE - INTERVAL '1 day', 'Present'),
(6, CURRENT_DATE - INTERVAL '1 day', 'Present');

-- Insert Pre-existing Leave Allocation Requests (Indian leave types)
INSERT INTO leaves (emp_id, start_date, end_date, leave_type, status, reason) VALUES
(2, CURRENT_DATE + INTERVAL '5 days',  CURRENT_DATE + INTERVAL '7 days',  'Casual',       'Approved', 'Personal family function in native place.'),
(3, CURRENT_DATE + INTERVAL '10 days', CURRENT_DATE + INTERVAL '11 days', 'Sick',         'Pending',  'Scheduled medical check-up at Apollo Hospital.'),
(4, CURRENT_DATE - INTERVAL '10 days', CURRENT_DATE - INTERVAL '8 days',  'Earned',       'Approved', 'Annual family vacation to Goa.'),
(5, CURRENT_DATE + INTERVAL '2 days',  CURRENT_DATE + INTERVAL '2 days',  'Casual',       'Pending',  'Attending cousin wedding ceremony.'),
(6, CURRENT_DATE - INTERVAL '30 days', CURRENT_DATE - INTERVAL '20 days', 'Maternity',    'Approved', 'Maternity leave as per company policy.');

-- Seed Historic System Payroll Distributions (Indian Rupee - INR)
-- Salaries reflect realistic Indian IT/corporate sector packages (monthly CTC components)
INSERT INTO payroll (emp_id, pay_period_month, pay_period_year, basic_salary, bonus, tax) VALUES
(1, 6, 2026, 75000.00,  8000.00, 9500.00),
(2, 6, 2026, 65000.00, 12000.00, 8200.00),
(3, 6, 2026, 45000.00,  5000.00, 5100.00),
(4, 6, 2026, 58000.00, 10000.00, 7200.00),
(5, 6, 2026, 70000.00,  7500.00, 9000.00),
(6, 6, 2026, 52000.00,  4000.00, 6100.00);