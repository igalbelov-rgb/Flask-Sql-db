"""Office service - Business logic for offices."""

from database.db import execute_query
from database.models import Office

class OfficeService:
    """Service for office operations."""
    
    @staticmethod
    def create_office(floor, room_number, capacity):
        """Create a new office."""
        office = Office(floor, room_number, capacity)
        
        # Validate
        errors = office.validate()
        if errors:
            raise ValueError(', '.join(errors))
        
        # Insert into database
        query = '''
            INSERT INTO offices (floor, room_number, capacity)
            VALUES (?, ?, ?)
        '''
        office_id = execute_query(query, (floor, room_number, capacity))
        office.id = office_id
        
        return office.to_dict()
    
    @staticmethod
    def get_office(office_id):
        """Get office by ID with employee count."""
        query = '''
            SELECT 
                o.id, o.floor, o.room_number, o.capacity,
                COUNT(e.id) as employee_count
            FROM offices o
            LEFT JOIN employees e ON e.office_id = o.id
            WHERE o.id = ?
            GROUP BY o.id
        '''
        row = execute_query(query, (office_id,), fetch_one=True)
        
        if not row:
            return None
        
        office_dict = dict(row)
        office_dict['status'] = OfficeService._get_status(
            office_dict['employee_count'],
            office_dict['capacity']
        )
        office_dict['available_slots'] = max(0, office_dict['capacity'] - office_dict['employee_count'])

        return office_dict
    
    @staticmethod
    def get_all_offices(filter_by=None):
        """Get all offices with employee counts and status.
        
        filter_by: 'empty', 'available', 'over_capacity', or None for all
        """
        query = '''
            SELECT 
                o.id, o.floor, o.room_number, o.capacity,
                COUNT(e.id) as employee_count
            FROM offices o
            LEFT JOIN employees e ON e.office_id = o.id
            GROUP BY o.id
            ORDER BY o.floor, o.room_number
        '''
        
        rows = execute_query(query)
        offices = []
        
        for row in rows:
            office_dict = dict(row)
            status = OfficeService._get_status(
                office_dict['employee_count'],
                office_dict['capacity']
            )
            office_dict['status'] = status
            office_dict['available_slots'] = max(0, office_dict['capacity'] - office_dict['employee_count'])
            
            # Filter if requested
            if filter_by:
                if filter_by == 'empty' and office_dict['employee_count'] == 0:
                    offices.append(office_dict)
                elif filter_by == 'available' and 0 < office_dict['employee_count'] < office_dict['capacity']:
                    offices.append(office_dict)
                elif filter_by == 'over_capacity' and office_dict['employee_count'] > office_dict['capacity']:
                    offices.append(office_dict)
            else:
                offices.append(office_dict)
        
        return offices
    
    @staticmethod
    def update_office(office_id, floor=None, room_number=None, capacity=None):
        """Update an office."""
        # Get current office
        current = OfficeService.get_office(office_id)
        if not current:
            raise ValueError('Office not found')
        
        # Use provided values or keep current
        floor = floor if floor is not None else current['floor']
        room_number = room_number if room_number is not None else current['room_number']
        capacity = capacity if capacity is not None else current['capacity']
        
        office = Office(floor, room_number, capacity, office_id)
        
        # Validate
        errors = office.validate()
        if errors:
            raise ValueError(', '.join(errors))
        
        # Update database
        query = '''
            UPDATE offices
            SET floor = ?, room_number = ?, capacity = ?
            WHERE id = ?
        '''
        execute_query(query, (floor, room_number, capacity, office_id))
        
        return OfficeService.get_office(office_id)
    
    @staticmethod
    def delete_office(office_id):
        """Delete an office (removes all employees from it first)."""
        # Remove employees from office
        query = 'UPDATE employees SET office_id = NULL WHERE office_id = ?'
        execute_query(query, (office_id,))
        
        # Delete office
        query = 'DELETE FROM offices WHERE id = ?'
        execute_query(query, (office_id,))
        
        return True
    
    @staticmethod
    def assign_employees(office_id, employee_ids):
        """Bulk assign multiple employees to an office."""
        # Validate office exists
        office = OfficeService.get_office(office_id)
        if not office:
            raise ValueError('Office not found')
        
        # Check capacity
        new_total = office['employee_count'] + len(employee_ids)
        if new_total > office['capacity']:
            raise ValueError(
                f'Cannot assign {len(employee_ids)} employees. '
                f'Office has capacity {office["capacity"]}, '
                f'already has {office["employee_count"]} employees. '
                f'Would exceed capacity by {new_total - office["capacity"]}'
            )
        
        # Assign all employees
        query = 'UPDATE employees SET office_id = ? WHERE id = ?'
        params = [(office_id, emp_id) for emp_id in employee_ids]
        
        try:
            for office_id_val, emp_id in params:
                execute_query(query, (office_id_val, emp_id))
            return True
        except Exception as e:
            raise ValueError(f'Failed to assign employees: {str(e)}')
    
    @staticmethod
    def _get_status(employee_count, capacity):
        """Determine office status based on occupancy."""
        if employee_count == 0:
            return 'empty'
        elif employee_count > capacity:
            return 'over_capacity'
        elif employee_count < capacity:
            return 'available'
        else:
            return 'full'
