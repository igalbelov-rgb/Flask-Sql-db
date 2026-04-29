"""Employee routes - REST API endpoints for employees."""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from services.employee_service import EmployeeService
from services.office_service import OfficeService

employee_bp = Blueprint('employees', __name__, url_prefix='/employees')

@employee_bp.route('/', methods=['GET'])
def list_employees():
    """Display all employees with optional sorting."""
    sort_by = request.args.get('sort', 'name')
    
    try:
        employees = EmployeeService.get_all_employees(sort_by=sort_by)
        return render_template('employees/list.html', employees=employees, current_sort=sort_by)
    except Exception as e:
        flash(f'Error loading employees: {str(e)}', 'error')
        return render_template('employees/list.html', employees=[], current_sort=sort_by)

@employee_bp.route('/<int:employee_id>', methods=['GET'])
def view_employee(employee_id):
    """View details of a single employee."""
    try:
        employee = EmployeeService.get_employee(employee_id)
        if not employee:
            flash('Employee not found', 'error')
            return redirect(url_for('employees.list_employees'))
        
        return render_template('employees/view.html', employee=employee)
    except Exception as e:
        flash(f'Error loading employee: {str(e)}', 'error')
        return redirect(url_for('employees.list_employees'))

@employee_bp.route('/add', methods=['GET', 'POST'])
def add_employee():
    """Add a new employee."""
    offices = OfficeService.get_all_offices()

    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            department = request.form.get('department', '').strip()
            hire_date = request.form.get('hire_date', '')
            salary = float(request.form.get('salary', 0))
            office_id = request.form.get('office_id')
            office_id = int(office_id) if office_id else None

            EmployeeService.create_employee(name, department, hire_date, salary, office_id)
            flash('Employee added successfully!', 'success')
            return redirect(url_for('employees.list_employees'))
        except ValueError as e:
            if 'could not convert string to float' in str(e).lower() or 'invalid literal' in str(e).lower():
                flash('Error: Salary must be a valid number', 'error')
            else:
                flash(f'Error: {str(e)}', 'error')
        except Exception as e:
            flash(f'Unexpected error: {str(e)}', 'error')
    
    return render_template('employees/add.html', offices=offices)

@employee_bp.route('/<int:employee_id>/edit', methods=['GET', 'POST'])
def edit_employee(employee_id):
    """Edit an existing employee."""
    employee = EmployeeService.get_employee(employee_id)
    if not employee:
        flash('Employee not found', 'error')
        return redirect(url_for('employees.list_employees'))
    
    offices = OfficeService.get_all_offices()
    
    if request.method == 'POST':
        try:
            name = request.form.get('name', employee['name']).strip()
            department = request.form.get('department', employee['department']).strip()
            hire_date = request.form.get('hire_date', employee['hire_date'])
            salary = float(request.form.get('salary', employee['salary']))
            office_id = request.form.get('office_id')
            office_id = int(office_id) if office_id else None

            EmployeeService.update_employee(employee_id, name, department, hire_date, salary, office_id)
            flash('Employee updated successfully!', 'success')
            return redirect(url_for('employees.view_employee', employee_id=employee_id))
        except ValueError as e:
            if 'could not convert string to float' in str(e).lower() or 'invalid literal' in str(e).lower():
                flash('Error: Salary must be a valid number', 'error')
            else:
                flash(f'Error: {str(e)}', 'error')
        except Exception as e:
            flash(f'Unexpected error: {str(e)}', 'error')
    
    return render_template('employees/edit.html', employee=employee, offices=offices)

@employee_bp.route('/<int:employee_id>/delete', methods=['POST'])
def delete_employee(employee_id):
    """Delete an employee."""
    try:
        EmployeeService.delete_employee(employee_id)
        flash('Employee deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting employee: {str(e)}', 'error')
    
    return redirect(url_for('employees.list_employees'))
