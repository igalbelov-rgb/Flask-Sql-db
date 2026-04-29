"""Office routes - REST API endpoints for offices."""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from services.office_service import OfficeService
from services.employee_service import EmployeeService

office_bp = Blueprint('offices', __name__, url_prefix='/offices')

@office_bp.route('/', methods=['GET'])
def list_offices():
    """Display all offices with optional filtering."""
    filter_by = request.args.get('filter')
    
    try:
        offices = OfficeService.get_all_offices(filter_by=filter_by)
        return render_template('offices/list.html', offices=offices, current_filter=filter_by)
    except Exception as e:
        flash(f'Error loading offices: {str(e)}', 'error')
        return render_template('offices/list.html', offices=[], current_filter=filter_by)

@office_bp.route('/<int:office_id>', methods=['GET'])
def view_office(office_id):
    """View details of a single office."""
    try:
        office = OfficeService.get_office(office_id)
        if not office:
            flash('Office not found', 'error')
            return redirect(url_for('offices.list_offices'))
        
        employees = EmployeeService.get_employees_by_office(office_id)
        return render_template('offices/view.html', office=office, employees=employees)
    except Exception as e:
        flash(f'Error loading office: {str(e)}', 'error')
        return redirect(url_for('offices.list_offices'))

@office_bp.route('/add', methods=['GET', 'POST'])
def add_office():
    """Add a new office."""
    if request.method == 'POST':
        try:
            floor = int(request.form.get('floor', 0))
            room_number = request.form.get('room_number', '').strip()
            capacity = int(request.form.get('capacity', 0))

            OfficeService.create_office(floor, room_number, capacity)
            flash('Office added successfully!', 'success')
            return redirect(url_for('offices.list_offices'))
        except ValueError as e:
            if 'invalid literal' in str(e).lower():
                flash('Error: Floor and capacity must be valid numbers', 'error')
            else:
                flash(f'Error: {str(e)}', 'error')
        except Exception as e:
            flash(f'Unexpected error: {str(e)}', 'error')
    
    return render_template('offices/add.html')

@office_bp.route('/<int:office_id>/edit', methods=['GET', 'POST'])
def edit_office(office_id):
    """Edit an existing office."""
    office = OfficeService.get_office(office_id)
    if not office:
        flash('Office not found', 'error')
        return redirect(url_for('offices.list_offices'))
    
    if request.method == 'POST':
        try:
            floor = int(request.form.get('floor', office['floor']))
            room_number = request.form.get('room_number', office['room_number']).strip()
            capacity = int(request.form.get('capacity', office['capacity']))

            OfficeService.update_office(office_id, floor, room_number, capacity)
            flash('Office updated successfully!', 'success')
            return redirect(url_for('offices.view_office', office_id=office_id))
        except ValueError as e:
            if 'invalid literal' in str(e).lower():
                flash('Error: Floor and capacity must be valid numbers', 'error')
            else:
                flash(f'Error: {str(e)}', 'error')
        except Exception as e:
            flash(f'Unexpected error: {str(e)}', 'error')
    
    return render_template('offices/edit.html', office=office)

@office_bp.route('/<int:office_id>/delete', methods=['POST'])
def delete_office(office_id):
    """Delete an office."""
    try:
        OfficeService.delete_office(office_id)
        flash('Office deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting office: {str(e)}', 'error')
    
    return redirect(url_for('offices.list_offices'))

@office_bp.route('/<int:office_id>/assign', methods=['GET', 'POST'])
def bulk_assign(office_id):
    """Bulk assign employees to an office."""
    office = OfficeService.get_office(office_id)
    if not office:
        flash('Office not found', 'error')
        return redirect(url_for('offices.list_offices'))
    
    # Get unassigned employees
    all_employees = EmployeeService.get_all_employees()
    unassigned_employees = [e for e in all_employees if e['office_id'] is None]
    
    if request.method == 'POST':
        employee_ids = request.form.getlist('employee_ids')
        employee_ids = [int(emp_id) for emp_id in employee_ids if emp_id]
        
        if not employee_ids:
            flash('Please select at least one employee', 'error')
        else:
            try:
                OfficeService.assign_employees(office_id, employee_ids)
                flash(f'Successfully assigned {len(employee_ids)} employee(s) to office!', 'success')
                return redirect(url_for('offices.view_office', office_id=office_id))
            except ValueError as e:
                flash(f'Error: {str(e)}', 'error')
            except Exception as e:
                flash(f'Unexpected error: {str(e)}', 'error')
    
    return render_template('offices/bulk_assign.html', 
                         office=office, 
                         employees=unassigned_employees)
