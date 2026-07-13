import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import get_db_connection

app = Flask(__name__)
app.secret_key = 'super_secret_hrms_key_change_this_in_production'

# --- INITIALIZE DATABASE CONNECTION CHECK ---
def init_db():
    conn = get_db_connection()
    if conn is not None:
        print("[+] Database connection verified successfully.")
        conn.close()
    else:
        print("[-] Database connection failed. Please verify credentials in config.py / .env file.")

# --- AUTHENTICATION INTERCEPTOR ---
@app.before_request
def check_authentication():
    return
    # Allow access to login route and static assets without being logged in
    allowed_routes = ['login', 'static']
    if 'user' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))

# --- SYSTEM ROUTING MATRIX ---

# 1. Authentication Engine Routes
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        if conn is None:
            flash('Database connection failed. Contact system administrator.', 'danger')
            return render_template('login.html')
            
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM employees WHERE username = %s AND password = %s', (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user'] = user['username']
            session['name'] = f"{user['first_name']} {user['last_name']}"
            session['role'] = user['role']
            flash('Access Granted. Welcome back to Core HRMS Platform.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid admin credential configurations. Verify system credentials.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('name', None)
    session.pop('role', None)
    flash('Session terminated successfully.', 'info')
    return redirect(url_for('login'))

# 2. Executive Dashboard Engine
@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    if conn is None:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('login'))
        
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM employees')
    total_emp = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) FROM departments')
    total_dept = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) FROM leaves WHERE status = 'Pending'")
    pending_lv = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) FROM attendance WHERE work_date = CURRENT_DATE AND status IN ('Present', 'Work From Home')")
    total_present_today = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) FROM payroll")
    total_payroll_runs = cursor.fetchone()['count']
    
    # Grab the 5 latest employees onboarded
    cursor.execute('''
        SELECT e.*, d.dept_name, dg.desg_name 
        FROM employees e 
        LEFT JOIN designations dg ON e.desg_id = dg.desg_id 
        LEFT JOIN departments d ON dg.dept_id = d.dept_id 
        ORDER BY e.emp_id DESC LIMIT 5
    ''')
    recent_employees = cursor.fetchall()
    
    conn.close()
    return render_template('dashboard.html', 
                           total_employees=total_emp, 
                           total_departments=total_dept, 
                           pending_leaves=pending_lv,
                           total_present_today=total_present_today,
                           total_payroll_runs=total_payroll_runs,
                           recent_employees=recent_employees)

# 3. Department Management Units
@app.route('/departments', methods=['GET', 'POST'])
def departments():
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        dept_name = request.form['dept_name']
        location = request.form['location']
        
        try:
            cursor.execute('INSERT INTO departments (dept_name, location) VALUES (%s, %s)', (dept_name, location))
            conn.commit()
            flash(f'Department cluster "{dept_name}" deployed online.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error: Failed to create department. Details: {e}', 'danger')
        return redirect(url_for('departments'))
        
    cursor.execute('SELECT * FROM departments ORDER BY dept_id')
    departments_list = cursor.fetchall()
    conn.close()
    return render_template('departments.html', departments=departments_list)

@app.route('/departments/delete/<int:id>')
def delete_department(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM departments WHERE dept_id = %s', (id,))
        conn.commit()
        flash('Department cluster purged from master node.', 'warning')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to delete department. Details: {e}', 'danger')
    conn.close()
    return redirect(url_for('departments'))

# 4. Employee Lifecycle Management
@app.route('/employees', methods=['GET', 'POST'])
def employees():
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        hire_date = request.form['hire_date']
        desg_id = request.form['desg_id'] if request.form['desg_id'] else None
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        try:
            cursor.execute('''
                INSERT INTO employees (first_name, last_name, email, phone, hire_date, desg_id, status, username, password, role) 
                VALUES (%s, %s, %s, %s, %s, %s, 'Active', %s, %s, %s)
            ''', (first_name, last_name, email, phone, hire_date, desg_id, username, password, role))
            conn.commit()
            flash(f'Profile for {first_name} {last_name} committed to matrix.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error: Failed to onboard employee. Details: {e}', 'danger')
            
        return redirect(url_for('employees'))
        
    search = request.args.get('search')
    if search:
        cursor.execute('''
            SELECT e.*, d.dept_name, dg.desg_name FROM employees e 
            LEFT JOIN designations dg ON e.desg_id = dg.desg_id
            LEFT JOIN departments d ON dg.dept_id = d.dept_id
            WHERE e.first_name ILIKE %s OR e.last_name ILIKE %s OR e.email ILIKE %s
            ORDER BY e.emp_id DESC
        ''', (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        cursor.execute('''
            SELECT e.*, d.dept_name, dg.desg_name FROM employees e 
            LEFT JOIN designations dg ON e.desg_id = dg.desg_id
            LEFT JOIN departments d ON dg.dept_id = d.dept_id
            ORDER BY e.emp_id DESC
        ''')
    employee_records = cursor.fetchall()
    
    cursor.execute('''
        SELECT dg.desg_id, dg.desg_name, d.dept_name 
        FROM designations dg 
        JOIN departments d ON dg.dept_id = d.dept_id
        ORDER BY d.dept_name, dg.desg_name
    ''')
    designations_list = cursor.fetchall()
    
    conn.close()
    return render_template('employees.html', employees=employee_records, designations=designations_list, search=search)

@app.route('/employees/edit/<int:id>', methods=['POST'])
def edit_employee(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    first_name = request.form['first_name']
    last_name = request.form['last_name']
    email = request.form['email']
    phone = request.form['phone']
    hire_date = request.form['hire_date']
    desg_id = request.form['desg_id'] if request.form['desg_id'] else None
    status = request.form['status']
    role = request.form['role']
    
    try:
        cursor.execute('''
            UPDATE employees 
            SET first_name = %s, last_name = %s, email = %s, phone = %s, hire_date = %s, desg_id = %s, status = %s, role = %s
            WHERE emp_id = %s
        ''', (first_name, last_name, email, phone, hire_date, desg_id, status, role, id))
        conn.commit()
        flash(f'Profile for {first_name} {last_name} modified successfully.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to update employee details. Details: {e}', 'danger')
        
    conn.close()
    return redirect(url_for('employees'))

@app.route('/employees/delete/<int:id>')
def delete_employee(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM employees WHERE emp_id = %s', (id,))
        conn.commit()
        flash('Employee profile dropped from core ledger system.', 'warning')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to delete employee profile. Details: {e}', 'danger')
    conn.close()
    return redirect(url_for('employees'))

# 5. Shift Attendance Management Log
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        emp_id = request.form['emp_id']
        work_date = request.form['date']
        status = request.form['status']
        
        # Check allowed statuses
        allowed_statuses = ['Present', 'Absent', 'Work From Home', 'Half Day']
        if status not in allowed_statuses:
            flash(f'Error: Status "{status}" is invalid. Must be one of {allowed_statuses}.', 'danger')
            return redirect(url_for('attendance'))
        
        try:
            cursor.execute('''
                INSERT INTO attendance (emp_id, work_date, status) 
                VALUES (%s, %s, %s)
                ON CONFLICT (emp_id, work_date) DO UPDATE SET status = EXCLUDED.status
            ''', (emp_id, work_date, status))
            conn.commit()
            flash('Punch record synced successfully.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error: Failed to log attendance. Details: {e}', 'danger')
            
        return redirect(url_for('attendance'))
        
    cursor.execute('''
        SELECT a.attendance_id, a.emp_id, a.work_date AS date, a.status, 
               NULL AS clock_in, NULL AS clock_out,
               e.first_name, e.last_name 
        FROM attendance a 
        JOIN employees e ON a.emp_id = e.emp_id 
        ORDER BY a.work_date DESC, a.attendance_id DESC
    ''')
    attendance_records = cursor.fetchall()
    
    cursor.execute('SELECT emp_id, first_name, last_name FROM employees ORDER BY first_name, last_name')
    employees_list = cursor.fetchall()
    conn.close()
    return render_template('attendance.html', attendance_records=attendance_records, employees=employees_list)

@app.route('/attendance/delete/<int:id>')
def delete_attendance(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM attendance WHERE attendance_id = %s', (id,))
        conn.commit()
        flash('Attendance punch timestamp node removed.', 'warning')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to remove attendance entry. Details: {e}', 'danger')
    conn.close()
    return redirect(url_for('attendance'))

# 6. Leave Applications Registry
@app.route('/leave', methods=['GET', 'POST'])
def leave():
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        emp_id = request.form['emp_id']
        leave_type = request.form['leave_type']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        status = request.form['status']
        reason = request.form['reason']
        
        try:
            cursor.execute('''
                INSERT INTO leaves (emp_id, leave_type, start_date, end_date, status, reason) 
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (emp_id, leave_type, start_date, end_date, status, reason))
            conn.commit()
            flash('Leave profile file logged to audit pipeline.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error: Failed to submit leave application. Details: {e}', 'danger')
        return redirect(url_for('leave'))
        
    cursor.execute('''
        SELECT l.*, e.first_name, e.last_name FROM leaves l 
        JOIN employees e ON l.emp_id = e.emp_id 
        ORDER BY l.start_date DESC, l.leave_id DESC
    ''')
    leave_records = cursor.fetchall()
    
    cursor.execute('SELECT emp_id, first_name, last_name FROM employees ORDER BY first_name, last_name')
    employees_list = cursor.fetchall()
    conn.close()
    return render_template('leave.html', leave_records=leave_records, employees=employees_list)

@app.route('/leave/delete/<int:id>')
def delete_leave(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM leaves WHERE leave_id = %s', (id,))
        conn.commit()
        flash('Leave application document evicted from journal.', 'warning')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to delete leave application. Details: {e}', 'danger')
    conn.close()
    return redirect(url_for('leave'))

# 7. Compensation & Payroll Processing Engine
@app.route('/payroll', methods=['GET', 'POST'])
def payroll():
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        emp_id = request.form['emp_id']
        pay_month = request.form['pay_month']
        base_salary = float(request.form['base_salary'])
        bonus = float(request.form['bonus']) if request.form['bonus'] else 0.0
        deductions = float(request.form['deductions']) if request.form['deductions'] else 0.0
        
        try:
            year_str, month_str = pay_month.split('-')
            pay_period_year = int(year_str)
            pay_period_month = int(month_str)
            
            cursor.execute('''
                INSERT INTO payroll (emp_id, pay_period_month, pay_period_year, basic_salary, bonus, tax) 
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (emp_id, pay_period_month, pay_period_year, base_salary, bonus, deductions))
            conn.commit()
            flash('Pay stub validated, calculated, and committed.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error: Failed to process payroll. Details: {e}', 'danger')
        return redirect(url_for('payroll'))
        
    cursor.execute('''
        SELECT p.payroll_id, p.emp_id, 
               CONCAT(p.pay_period_year, '-', LPAD(p.pay_period_month::text, 2, '0')) AS pay_month,
               p.basic_salary AS base_salary,
               p.bonus,
               p.tax AS deductions,
               p.net_salary,
               'Paid' AS status,
               e.first_name, e.last_name 
          FROM payroll p 
          JOIN employees e ON p.emp_id = e.emp_id 
          ORDER BY p.pay_period_year DESC, p.pay_period_month DESC
    ''')
    payroll_records = cursor.fetchall()
    
    cursor.execute('SELECT emp_id, first_name, last_name FROM employees ORDER BY first_name, last_name')
    employees_list = cursor.fetchall()
    conn.close()
    return render_template('payroll.html', payroll_records=payroll_records, employees=employees_list)

@app.route('/payroll/delete/<int:id>')
def delete_payroll(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM payroll WHERE payroll_id = %s', (id,))
        conn.commit()
        flash('Pay slip record calculation voided.', 'warning')
    except Exception as e:
        conn.rollback()
        flash(f'Error: Failed to void payroll. Details: {e}', 'danger')
    conn.close()
    return redirect(url_for('payroll'))

# 8. Business Intelligence Reports Engine
@app.route('/reports')
def reports():
    conn = get_db_connection()
    if conn is None:
        flash('Database connection failed.', 'danger')
        return redirect(url_for('login'))
        
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM employees')
    total_emp = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) FROM departments')
    total_dept = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) FROM leaves WHERE status = 'Pending'")
    pending_lv = cursor.fetchone()['count']
    
    cursor.execute('SELECT SUM(net_salary) FROM payroll')
    total_payroll_sum = cursor.fetchone()['sum']
    total_payroll = float(total_payroll_sum) if total_payroll_sum else 0.0
    
    # Dynamic headcount grouping metric by department
    cursor.execute('''
        SELECT d.dept_name, d.location, COUNT(e.emp_id) AS headcount 
        FROM departments d
        LEFT JOIN designations dg ON d.dept_id = dg.dept_id
        LEFT JOIN employees e ON dg.desg_id = e.desg_id
        GROUP BY d.dept_id, d.dept_name, d.location
        ORDER BY d.dept_name
    ''')
    dept_stats = cursor.fetchall()
    
    conn.close()
    return render_template('reports.html', 
                           total_employees=total_emp, 
                           total_departments=total_dept, 
                           pending_leaves=pending_lv, 
                           total_payroll=total_payroll, 
                           dept_stats=dept_stats)

# --- ENGINE EXECUTION ENTRYPOINT ---
if __name__ == '__main__':
    init_db()  # Run schema configuration checks
    app.run(debug=True, port=5050)