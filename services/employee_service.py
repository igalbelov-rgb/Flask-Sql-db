"""Employee service - Business logic for employees."""

from datetime import datetime
from database.db import execute_query
from database.models import Employee

class EmployeeService:
    """Service for employee operations."""

    # Sentinel value to distinguish "not provided" from "explicitly None"
    _UNSET = object()

    @staticmethod
    def create_employee(name, department, hire_date, salary, office_id=None):
        """Create a new employee."""
        employee = Employee(name, department, hire_date, salary, office_id)
        
        # Validate
        errors = employee.validate()
        if errors:
            raise ValueError(', '.join(errors))
        
        # Insert into database
        query = '''
            INSERT INTO employees (name, department, hire_date, salary, office_id)
            VALUES (?, ?, ?, ?, ?)
        '''
        emp_id = execute_query(query, (name, department, hire_date, salary, office_id))
        employee.id = emp_id
        
        return EmployeeService._add_tenure(employee.to_dict())
    
    @staticmethod
    def get_employee(employee_id):
        """Get employee by ID with office details and tenure."""
        query = '''
            SELECT 
                e.id, e.name, e.department, e.hire_date, e.salary, e.office_id,
                o.floor, o.room_number, o.capacity
            FROM employees e
            LEFT JOIN offices o ON e.office_id = o.id
            WHERE e.id = ?
        '''
        row = execute_query(query, (employee_id,), fetch_one=True)
        
        if not row:
            return None
        
        employee_dict = dict(row)
        return EmployeeService._add_tenure(employee_dict)
    
    @staticmethod
    def get_all_employees(sort_by='name'):
        """Get all employees with office details and tenure.
        
        sort_by: 'name', 'hire_date', 'salary', or 'department'
        """
        query = '''
            SELECT 
                e.id, e.name, e.department, e.hire_date, e.salary, e.office_id,
                o.floor, o.room_number, o.capacity
            FROM employees e
            LEFT JOIN offices o ON e.office_id = o.id
        '''
        
        # Add ORDER BY clause based on sort_by parameter
        # Whitelist allowed sort columns to prevent SQL injection
        sort_map = {
            'name': 'e.name',
            'hire_date': 'e.hire_date DESC',
            'salary': 'e.salary DESC',
            'department': 'e.department'
        }

        # Validate sort_by against whitelist, default to 'name' if invalid
        if sort_by not in sort_map:
            sort_by = 'name'
        order_column = sort_map[sort_by]
        query += f' ORDER BY {order_column}'
        
        rows = execute_query(query)
        employees = [EmployeeService._add_tenure(dict(row)) for row in rows]
        
        return employees
    
    @staticmethod
    def update_employee(employee_id, name=None, department=None, hire_date=None,
                       salary=None, office_id=_UNSET):
        """Update an employee."""
        # Get current employee
        current = EmployeeService.get_employee(employee_id)
        if not current:
            raise ValueError('Employee not found')

        # Use provided values or keep current
        name = name if name is not None else current['name']
        department = department if department is not None else current['department']
        hire_date = hire_date if hire_date is not None else current['hire_date']
        salary = salary if salary is not None else current['salary']
        office_id = office_id if office_id is not EmployeeService._UNSET else current['office_id']
        
        employee = Employee(name, department, hire_date, salary, office_id, employee_id)
        
        # Validate
        errors = employee.validate()
        if errors:
            raise ValueError(', '.join(errors))
        
        # Update database
        query = '''
            UPDATE employees
            SET name = ?, department = ?, hire_date = ?, salary = ?, office_id = ?
            WHERE id = ?
        '''
        execute_query(query, (name, department, hire_date, salary, office_id, employee_id))
        
        return EmployeeService.get_employee(employee_id)
    
    @staticmethod
    def delete_employee(employee_id):
        """Delete an employee."""
        query = 'DELETE FROM employees WHERE id = ?'
        execute_query(query, (employee_id,))
        return True
    
    @staticmethod
    def get_employees_by_office(office_id):
        """Get all employees in a specific office."""
        query = '''
            SELECT 
                id, name, department, hire_date, salary, office_id
            FROM employees
            WHERE office_id = ?
            ORDER BY name
        '''
        rows = execute_query(query, (office_id,))
        employees = [EmployeeService._add_tenure(dict(row)) for row in rows]
        return employees
    
    @staticmethod
    def _add_tenure(employee_dict):
        """Add tenure calculation to employee dictionary."""
        try:
            hire_date = datetime.strptime(employee_dict['hire_date'], '%Y-%m-%d')
            today = datetime.now()
            
            # Calculate years and months of tenure
            years = today.year - hire_date.year
            months = today.month - hire_date.month
            
            if months < 0:
                years -= 1
                months += 12
            
            employee_dict['tenure_years'] = years
            employee_dict['tenure_months'] = months
            employee_dict['tenure_display'] = f'{years} years, {months} months'
            
        except (ValueError, TypeError):
            employee_dict['tenure_years'] = 0
            employee_dict['tenure_months'] = 0
            employee_dict['tenure_display'] = 'Unknown'
        
        return employee_dict
