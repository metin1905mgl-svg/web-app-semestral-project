# Flask web application for Employee Management System
# Main application file with all routes

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import csv
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Secret key for flash messages

# Database file name
DATABASE = 'employees.db'

def get_db_connection():
    # Function to get database connection
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    return conn

# Route for homepage - displays list of employees
@app.route('/')
def index():
    # Get search query and department filter from URL parameters
    search_query = request.args.get('search', '')
    department_filter = request.args.get('department', '')
    
    conn = get_db_connection()
    
    # Build SQL query based on filters
    query = "SELECT * FROM employees WHERE 1=1"
    params = []
    
    if search_query:
        query += " AND name LIKE ?"
        params.append(f'%{search_query}%')
    
    if department_filter:
        query += " AND department = ?"
        params.append(department_filter)
    
    query += " ORDER BY name"
    
    employees = conn.execute(query, params).fetchall()
    
    # Get all unique departments for filter dropdown
    departments = conn.execute("SELECT DISTINCT department FROM employees ORDER BY department").fetchall()
    
    conn.close()
    
    return render_template('index.html', employees=employees, departments=departments, 
                         search_query=search_query, department_filter=department_filter)

# Route for importing CSV file
@app.route('/import', methods=['GET', 'POST'])
def import_csv():
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        # Check if file is CSV
        if not file.filename.endswith('.csv'):
            flash('Please upload a CSV file', 'error')
            return redirect(request.url)
        
        # Read and process CSV file
        try:
            # Read CSV content
            stream = file.stream.read().decode("utf-8")
            csv_reader = csv.DictReader(stream.splitlines())
            
            conn = get_db_connection()
            count = 0
            
            # Insert each row into database
            for row in csv_reader:
                conn.execute(
                    'INSERT INTO employees (name, department, role, salary) VALUES (?, ?, ?, ?)',
                    (row['name'], row['department'], row['role'], float(row['salary']))
                )
                count += 1
            
            conn.commit()
            conn.close()
            
            flash(f'Successfully imported {count} employees', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f'Error importing file: {str(e)}', 'error')
            return redirect(request.url)
    
    # GET request - show import form
    return render_template('import.html')

# Route for employee detail page
@app.route('/employee/<int:employee_id>')
def employee_detail(employee_id):
    conn = get_db_connection()
    
    # Get employee by ID
    employee = conn.execute(
        'SELECT * FROM employees WHERE id = ?', (employee_id,)
    ).fetchone()
    
    conn.close()
    
    # Check if employee exists
    if employee is None:
        flash('Employee not found', 'error')
        return redirect(url_for('index'))
    
    return render_template('detail.html', employee=employee)

if __name__ == '__main__':
    # Initialize database if it doesn't exist
    if not os.path.exists(DATABASE):
        from database import init_db
        init_db()
    
    # Run the Flask application
    app.run(debug=True)

