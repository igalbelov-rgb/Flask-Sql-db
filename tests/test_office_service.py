"""Unit tests for office service business logic."""

import pytest
from services.office_service import OfficeService
from services.employee_service import EmployeeService
from datetime import datetime, timedelta


class TestOfficeCreation:
    """Test office creation and validation."""

    def test_create_valid_office(self):
        """Should create office with valid data."""
        office = OfficeService.create_office(floor=1, room_number='101', capacity=5)

        assert office['id'] is not None
        assert office['floor'] == 1
        assert office['room_number'] == '101'
        assert office['capacity'] == 5

    def test_create_office_invalid_floor(self):
        """Should reject negative floor."""
        with pytest.raises(ValueError, match='Floor must be between 0 and 50'):
            OfficeService.create_office(floor=-1, room_number='101', capacity=5)

    def test_create_office_invalid_capacity(self):
        """Should reject zero or negative capacity."""
        with pytest.raises(ValueError, match='Capacity must be a positive integer'):
            OfficeService.create_office(floor=1, room_number='101', capacity=0)

        with pytest.raises(ValueError, match='Capacity must be a positive integer'):
            OfficeService.create_office(floor=1, room_number='101', capacity=-5)

    def test_create_office_missing_room_number(self):
        """Should reject missing room number."""
        with pytest.raises(ValueError, match='Room number is required'):
            OfficeService.create_office(floor=1, room_number='', capacity=5)

    def test_create_office_duplicate_room_number(self):
        """Should reject duplicate room numbers."""
        OfficeService.create_office(floor=1, room_number='101', capacity=5)

        with pytest.raises(Exception):  # SQLite UNIQUE constraint
            OfficeService.create_office(floor=2, room_number='101', capacity=5)


class TestOfficeRetrieval:
    """Test office retrieval and queries."""

    def test_get_office_by_id(self, sample_office):
        """Should retrieve office with employee count."""
        office = OfficeService.get_office(sample_office['id'])

        assert office is not None
        assert office['id'] == sample_office['id']
        assert office['employee_count'] == 0
        assert office['status'] == 'empty'

    def test_get_nonexistent_office(self):
        """Should return None for nonexistent office."""
        office = OfficeService.get_office(99999)
        assert office is None

    def test_get_all_offices(self, sample_office):
        """Should list all offices."""
        offices = OfficeService.get_all_offices()

        assert len(offices) >= 1
        assert any(o['id'] == sample_office['id'] for o in offices)

    def test_office_includes_employee_count(self, sample_office):
        """Office should include employee count."""
        office = OfficeService.get_office(sample_office['id'])

        assert 'employee_count' in office
        assert isinstance(office['employee_count'], int)
        assert 'available_slots' in office

    def test_office_includes_status(self, sample_office):
        """Office should have correct status field."""
        office = OfficeService.get_office(sample_office['id'])

        assert 'status' in office
        assert office['status'] in ['empty', 'available', 'full', 'over_capacity']


class TestOfficeFiltering:
    """Test office filtering by status."""

    def test_filter_empty_offices(self):
        """Should filter empty offices."""
        office1 = OfficeService.create_office(1, '201', 5)
        office2 = OfficeService.create_office(2, '202', 3)

        # Add employee to office2
        emp = EmployeeService.create_employee(
            'John', 'Engineering', '2025-01-01', 50000, office2['id']
        )

        empty = OfficeService.get_all_offices(filter_by='empty')
        assert any(o['id'] == office1['id'] for o in empty)
        assert not any(o['id'] == office2['id'] for o in empty)

    def test_filter_available_offices(self):
        """Should filter offices with available slots."""
        office = OfficeService.create_office(1, '301', 3)

        # Add 1 employee (2 slots available)
        emp = EmployeeService.create_employee(
            'Jane', 'HR', '2025-01-01', 40000, office['id']
        )

        available = OfficeService.get_all_offices(filter_by='available')
        assert any(o['id'] == office['id'] for o in available)

    def test_filter_over_capacity(self):
        """Should filter over-capacity offices."""
        office = OfficeService.create_office(1, '401', 2)

        # Manually add 3 employees to exceed capacity
        for i in range(3):
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000, office['id']
            )

        over = OfficeService.get_all_offices(filter_by='over_capacity')
        assert any(o['id'] == office['id'] for o in over)


class TestOfficeUpdate:
    """Test office updates."""

    def test_update_office_floor(self, sample_office):
        """Should update office floor."""
        updated = OfficeService.update_office(sample_office['id'], floor=2)

        assert updated['floor'] == 2
        assert updated['room_number'] == sample_office['room_number']

    def test_update_office_capacity(self, sample_office):
        """Should update office capacity."""
        updated = OfficeService.update_office(sample_office['id'], capacity=10)

        assert updated['capacity'] == 10

    def test_update_nonexistent_office(self):
        """Should raise error for nonexistent office."""
        with pytest.raises(ValueError, match='Office not found'):
            OfficeService.update_office(99999, floor=5)

    def test_update_with_invalid_capacity(self, sample_office):
        """Should reject invalid capacity update."""
        with pytest.raises(ValueError, match='Capacity must be a positive integer'):
            OfficeService.update_office(sample_office['id'], capacity=0)


class TestOfficeDelete:
    """Test office deletion."""

    def test_delete_office(self, sample_office):
        """Should delete office."""
        OfficeService.delete_office(sample_office['id'])

        office = OfficeService.get_office(sample_office['id'])
        assert office is None

    def test_delete_office_cascades_employees(self):
        """Should set office_id to NULL for employees when office deleted."""
        office = OfficeService.create_office(1, '501', 3)
        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000, office['id']
        )

        OfficeService.delete_office(office['id'])

        # Employee should still exist but office_id should be NULL
        emp_after = EmployeeService.get_employee(emp['id'])
        assert emp_after is not None
        assert emp_after['office_id'] is None

    def test_delete_nonexistent_office(self):
        """Should handle deletion of nonexistent office gracefully."""
        # Should not raise error
        OfficeService.delete_office(99999)


class TestBulkAssignment:
    """Test bulk employee assignment to offices."""

    def test_assign_single_employee(self, sample_office):
        """Should assign single employee to office."""
        emp = EmployeeService.create_employee(
            'John', 'Engineering', '2025-01-01', 50000
        )

        OfficeService.assign_employees(sample_office['id'], [emp['id']])

        office = OfficeService.get_office(sample_office['id'])
        assert office['employee_count'] == 1

    def test_assign_multiple_employees(self, sample_office):
        """Should assign multiple employees in bulk."""
        emp_ids = []
        for i in range(3):
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000
            )
            emp_ids.append(emp['id'])

        OfficeService.assign_employees(sample_office['id'], emp_ids)

        office = OfficeService.get_office(sample_office['id'])
        assert office['employee_count'] == 3

    def test_assign_exceeds_capacity(self):
        """Should reject assignment that exceeds capacity."""
        office = OfficeService.create_office(1, '601', 2)  # capacity 2

        emp_ids = []
        for i in range(3):  # Try to assign 3
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000
            )
            emp_ids.append(emp['id'])

        with pytest.raises(ValueError, match='Would exceed capacity'):
            OfficeService.assign_employees(office['id'], emp_ids)

    def test_assign_to_full_office(self):
        """Should allow assignment exactly to capacity, reject over."""
        office = OfficeService.create_office(1, '701', 2)

        # Assign exactly to capacity
        emp_ids = []
        for i in range(2):
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000
            )
            emp_ids.append(emp['id'])

        OfficeService.assign_employees(office['id'], emp_ids)

        # Try to add one more
        emp_extra = EmployeeService.create_employee(
            'Extra', 'Dept', '2025-01-01', 50000
        )

        with pytest.raises(ValueError, match='Would exceed capacity'):
            OfficeService.assign_employees(office['id'], [emp_extra['id']])

    def test_assign_to_nonexistent_office(self):
        """Should reject assignment to nonexistent office."""
        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000
        )

        with pytest.raises(ValueError, match='Office not found'):
            OfficeService.assign_employees(99999, [emp['id']])

    def test_assign_empty_list(self, sample_office):
        """Should handle empty employee list gracefully."""
        # Should not raise error, just do nothing
        OfficeService.assign_employees(sample_office['id'], [])

        office = OfficeService.get_office(sample_office['id'])
        assert office['employee_count'] == 0

    def test_assign_incremental(self, sample_office):
        """Should allow multiple assignment calls."""
        office = OfficeService.create_office(1, '801', 4)

        # First assignment: 2 employees
        emp_ids_1 = []
        for i in range(2):
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000
            )
            emp_ids_1.append(emp['id'])

        OfficeService.assign_employees(office['id'], emp_ids_1)
        office = OfficeService.get_office(office['id'])
        assert office['employee_count'] == 2

        # Second assignment: 2 more employees
        emp_ids_2 = []
        for i in range(2, 4):
            emp = EmployeeService.create_employee(
                f'Employee{i}', 'Dept', '2025-01-01', 50000
            )
            emp_ids_2.append(emp['id'])

        OfficeService.assign_employees(office['id'], emp_ids_2)
        office = OfficeService.get_office(office['id'])
        assert office['employee_count'] == 4


class TestOfficeStatus:
    """Test office status calculations."""

    def test_status_empty(self, sample_office):
        """Empty office should have 'empty' status."""
        office = OfficeService.get_office(sample_office['id'])
        assert office['status'] == 'empty'

    def test_status_available(self):
        """Office with some slots should be 'available'."""
        office = OfficeService.create_office(1, '901', 3)
        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000, office['id']
        )

        office = OfficeService.get_office(office['id'])
        assert office['status'] == 'available'

    def test_status_full(self):
        """Office at capacity should be 'full'."""
        office = OfficeService.create_office(1, '1001', 1)
        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000, office['id']
        )

        office = OfficeService.get_office(office['id'])
        assert office['status'] == 'full'

    def test_status_over_capacity(self):
        """Office over capacity should be 'over_capacity'."""
        office = OfficeService.create_office(1, '1101', 1)

        # Manually add 2 employees to exceed capacity
        emp1 = EmployeeService.create_employee(
            'Emp1', 'Dept', '2025-01-01', 50000, office['id']
        )
        emp2 = EmployeeService.create_employee(
            'Emp2', 'Dept', '2025-01-01', 50000, office['id']
        )

        office = OfficeService.get_office(office['id'])
        assert office['status'] == 'over_capacity'


class TestOfficeAvailableSlots:
    """Test available slots calculation."""

    def test_available_slots_empty(self, sample_office):
        """Empty office should show full capacity as available."""
        office = OfficeService.get_office(sample_office['id'])
        assert office['available_slots'] == sample_office['capacity']

    def test_available_slots_partial(self):
        """Partial office should show correct available slots."""
        office = OfficeService.create_office(1, '1201', 5)

        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000, office['id']
        )

        office = OfficeService.get_office(office['id'])
        assert office['available_slots'] == 4

    def test_available_slots_full(self):
        """Full office should show zero available slots."""
        office = OfficeService.create_office(1, '1301', 2)

        for i in range(2):
            emp = EmployeeService.create_employee(
                f'Emp{i}', 'Dept', '2025-01-01', 50000, office['id']
            )

        office = OfficeService.get_office(office['id'])
        assert office['available_slots'] == 0

    def test_available_slots_over_capacity(self):
        """Over-capacity office should show zero available (negative handled)."""
        office = OfficeService.create_office(1, '1401', 1)

        for i in range(2):
            emp = EmployeeService.create_employee(
                f'Emp{i}', 'Dept', '2025-01-01', 50000, office['id']
            )

        office = OfficeService.get_office(office['id'])
        assert office['available_slots'] == 0  # max(0, 1-2) = 0
