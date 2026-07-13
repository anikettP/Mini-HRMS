import sqlite3

def inject_dummy_data():
    conn = sqlite3.connect('hrms.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT OR IGNORE INTO departments (dept_id, dept_name, location) VALUES (1, 'Engineering', 'Floor 3')")
        cursor.execute("INSERT OR IGNORE INTO departments (dept_id, dept_name, location) VALUES (2, 'Human Resources', 'Floor 1')")
        cursor.execute("INSERT OR IGNORE INTO departments (dept_id, dept_name, location) VALUES (3, 'Finance', 'Floor 2')")
        
        cursor.execute("""
            INSERT OR IGNORE INTO employees (emp_id, first_name, last_name, email, phone, role, dept_id) 
            VALUES (101, 'Amit', 'Sharma', 'amit@hrms.com', '9876543210', 'Software Engineer', 1)
        """)
        cursor.execute("""
            INSERT OR IGNORE INTO employees (emp_id, first_name, last_name, email, phone, role, dept_id) 
            VALUES (102, 'Rahul', 'Verma', 'rahul@hrms.com', '9876543211', 'HR Specialist', 2)
        """)
        cursor.execute("""
            INSERT OR IGNORE INTO employees (emp_id, first_name, last_name, email, phone, role, dept_id) 
            VALUES (103, 'Priya', 'Singh', 'priya@hrms.com', '9876543212', 'Financial Analyst', 3)
        """)
        
        cursor.execute("""
            INSERT OR IGNORE INTO attendance (emp_id, date, status, clock_in, clock_out) 
            VALUES (101, '2026-07-10', 'Present', '09:00 AM', '06:00 PM')
        """)
        cursor.execute("""
            INSERT OR IGNORE INTO attendance (emp_id, date, status, clock_in, clock_out) 
            VALUES (102, '2026-07-10', 'Present', '09:15 AM', '06:15 PM')
        """)
        
        conn.commit()
        print("[+] Dummy data injected successfully into hrms.db!")
        
    except sqlite3.Error as e:
        print(f"[-] Error inserting data: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    inject_dummy_data()