"""Data models for Office and Employee."""

class Office:
    """Represents an office in the building."""
    
    def __init__(self, floor, room_number, capacity, id=None):
        self.id = id
        self.floor = floor
        self.room_number = room_number
        self.capacity = capacity
    
    def to_dict(self):
        """Convert office to dictionary."""
        return {
            'id': self.id,
            'floor': self.floor,
            'room_number': self.room_number,
            'capacity': self.capacity
        }
    
    @staticmethod
    def from_dict(data):
        """Create Office from dictionary."""
        return Office(
            floor=data['floor'],
            room_number=data['room_number'],
            capacity=data['capacity'],
            id=data.get('id')
        )
    
    def validate(self):
        """Validate office data."""
        errors = []

        if not isinstance(self.floor, int) or self.floor < 0 or self.floor > 50:
            errors.append('Floor must be between 0 and 50')

        if not self.room_number or not isinstance(self.room_number, str):
            errors.append('Room number is required')
        elif len(self.room_number) > 10:
            errors.append('Room number must be 10 characters or less')

        if not isinstance(self.capacity, int) or self.capacity <= 0:
            errors.append('Capacity must be a positive integer')

        return errors if errors else None


class Employee:
    """Represents an employee."""
    
    def __init__(self, name, department, hire_date, salary, office_id=None, id=None):
        self.id = id
        self.name = name
        self.department = department
        self.hire_date = hire_date  # Should be a date string or datetime object
        self.salary = salary
        self.office_id = office_id
    
    def to_dict(self):
        """Convert employee to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'department': self.department,
            'hire_date': self.hire_date,
            'salary': self.salary,
            'office_id': self.office_id
        }
    
    @staticmethod
    def from_dict(data):
        """Create Employee from dictionary."""
        return Employee(
            name=data['name'],
            department=data['department'],
            hire_date=data['hire_date'],
            salary=data['salary'],
            office_id=data.get('office_id'),
            id=data.get('id')
        )
    
    def validate(self):
        """Validate employee data."""
        from datetime import datetime
        
        errors = []
        
        if not self.name or not isinstance(self.name, str) or len(self.name.strip()) < 2:
            errors.append('Name is required and must be at least 2 characters')
        elif len(self.name) > 100:
            errors.append('Name must be 100 characters or less')

        if not self.department or not isinstance(self.department, str):
            errors.append('Department is required')
        elif len(self.department) > 50:
            errors.append('Department must be 50 characters or less')
        
        # Validate hire_date
        try:
            if isinstance(self.hire_date, str):
                datetime.strptime(self.hire_date, '%Y-%m-%d')
            elif not isinstance(self.hire_date, (datetime, type(None))):
                errors.append('Hire date must be a valid date')
        except ValueError:
            errors.append('Hire date must be in YYYY-MM-DD format')
        
        if not isinstance(self.salary, (int, float)) or self.salary <= 0:
            errors.append('Salary must be a positive number')
        elif self.salary > 1000000:
            errors.append('Salary must be under 1,000,000')

        return errors if errors else None
