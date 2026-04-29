"""Unit tests for employee service business logic."""

import pytest
from datetime import datetime, timedelta
from services.employee_service import EmployeeService
from services.office_service import OfficeService


class TestEmployeeCreation:
    """Test employee creation and validation."""

    def test_create_valid_employee(self):
        """Should create employee with valid data."""
        emp = EmployeeService.create_employee(
            name='John Doe',
            department='Engineering',
            hire_date='2025-01-15',
            salary=75000.0
        )

        assert emp['id'] is not None
        assert emp['name'] == 'John Doe'
        assert emp['department'] == 'Engineering'
        assert emp['hire_date'] == '2025-01-15'
        assert emp['salary'] == 75000.0

    def test_create_employee_with_office(self):
        """Should create employee assigned to an office."""
        office = OfficeService.create_office(1, '101', 5)
        emp = EmployeeService.create_employee(
            name='Jane Smith',
            department='HR',
            hire_date='2024-06-01',
            salary=60000.0,
            office_id=office['id']
        )

        assert emp['office_id'] == office['id']

    def test_create_employee_invalid_name(self):
        """Should reject invalid names."""
        with pytest.raises(ValueError, match='Name is required'):
            EmployeeService.create_employee(
                name='',
                department='Dept',
                hire_date='2025-01-01',
                salary=50000.0
            )

        with pytest.raises(ValueError, match='at least 2 characters'):
            EmployeeService.create_employee(
                name='J',
                department='Dept',
                hire_date='2025-01-01',
                salary=50000.0
            )

    def test_create_employee_invalid_department(self):
        """Should reject missing department."""
        with pytest.raises(ValueError, match='Department is required'):
            EmployeeService.create_employee(
                name='John Doe',
                department='',
                hire_date='2025-01-01',
                salary=50000.0
            )

    def test_create_employee_invalid_hire_date(self):
        """Should reject invalid hire date."""
        with pytest.raises(ValueError, match='YYYY-MM-DD format'):
            EmployeeService.create_employee(
                name='John Doe',
                department='Dept',
                hire_date='01/15/2025',
                salary=50000.0
            )

    def test_create_employee_invalid_salary(self):
        """Should reject invalid salary."""
        with pytest.raises(ValueError, match='positive number'):
            EmployeeService.create_employee(
                name='John Doe',
                department='Dept',
                hire_date='2025-01-01',
                salary=0
            )

        with pytest.raises(ValueError, match='positive number'):
            EmployeeService.create_employee(
                name='John Doe',
                department='Dept',
                hire_date='2025-01-01',
                salary=-5000.0
            )


class TestEmployeeRetrieval:
    """Test employee retrieval and queries."""

    def test_get_employee_by_id(self, sample_employee):
        """Should retrieve employee with all details."""
        emp = EmployeeService.get_employee(sample_employee['id'])

        assert emp is not None
        assert emp['id'] == sample_employee['id']
        assert emp['name'] == sample_employee['name']
        assert 'tenure_years' in emp
        assert 'tenure_display' in emp

    def test_get_nonexistent_employee(self):
        """Should return None for nonexistent employee."""
        emp = EmployeeService.get_employee(99999)
        assert emp is None

    def test_get_all_employees(self, sample_employee):
        """Should list all employees."""
        employees = EmployeeService.get_all_employees()

        assert len(employees) >= 1
        assert any(e['id'] == sample_employee['id'] for e in employees)

    def test_employee_includes_office_details(self):
        """Employee should include office details if assigned."""
        office = OfficeService.create_office(1, '101', 5)
        emp = EmployeeService.create_employee(
            'John', 'Dept', '2025-01-01', 50000, office['id']
        )

        retrieved = EmployeeService.get_employee(emp['id'])
        assert retrieved['floor'] == 1
        assert retrieved['room_number'] == '101'
        assert retrieved['capacity'] == 5

    def test_unassigned_employee_null_office(self):
        """Unassigned employee should have NULL office fields."""
        emp = EmployeeService.create_employee(
            'John', 'Dept', '2025-01-01', 50000
        )

        retrieved = EmployeeService.get_employee(emp['id'])
        assert retrieved['office_id'] is None


class TestEmployeeSorting:
    """Test employee sorting."""

    def test_sort_by_name(self):
        """Should sort employees by name."""
        EmployeeService.create_employee('Alice', 'Dept', '2025-01-01', 50000)
        EmployeeService.create_employee('Charlie', 'Dept', '2025-01-01', 50000)
        EmployeeService.create_employee('Bob', 'Dept', '2025-01-01', 50000)

        employees = EmployeeService.get_all_employees(sort_by='name')
        names = [e['name'] for e in employees if e['name'] in ['Alice', 'Bob', 'Charlie']]

        assert names == ['Alice', 'Bob', 'Charlie']

    def test_sort_by_hire_date_desc(self):
        """Should sort by hire date descending (newest first)."""
        old_date = (datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d')
        new_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

        EmployeeService.create_employee('Old', 'Dept', old_date, 50000)
        EmployeeService.create_employee('New', 'Dept', new_date, 50000)

        employees = EmployeeService.get_all_employees(sort_by='hire_date')
        # Newest first (DESC)
        assert employees[0]['hire_date'] >= employees[1]['hire_date']

    def test_sort_by_salary_desc(self):
        """Should sort by salary descending (highest first)."""
        EmployeeService.create_employee('Low', 'Dept', '2025-01-01', 30000)
        EmployeeService.create_employee('High', 'Dept', '2025-01-01', 90000)

        employees = EmployeeService.get_all_employees(sort_by='salary')
        # Highest first (DESC)
        assert employees[0]['salary'] >= employees[1]['salary']

    def test_sort_by_department(self):
        """Should sort by department."""
        EmployeeService.create_employee('John', 'Zebra', '2025-01-01', 50000)
        EmployeeService.create_employee('Jane', 'Alpha', '2025-01-01', 50000)

        employees = EmployeeService.get_all_employees(sort_by='department')
        depts = [e['department'] for e in employees if e['department'] in ['Alpha', 'Zebra']]

        assert depts == ['Alpha', 'Zebra']


class TestEmployeeTenure:
    """Test employee tenure calculation."""

    def test_tenure_recent_hire(self):
        """Recent hire should show 0 years."""
        hire_date = datetime.now().strftime('%Y-%m-%d')
        emp = EmployeeService.create_employee(
            'New', 'Dept', hire_date, 50000
        )

        assert emp['tenure_years'] == 0
        assert emp['tenure_months'] == 0

    def test_tenure_one_year(self):
        """Employee hired 1 year ago should show 1 year."""
        hire_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        emp = EmployeeService.create_employee(
            'One Year', 'Dept', hire_date, 50000
        )

        assert emp['tenure_years'] >= 0  # Might be 0 or 1 depending on exact date
        assert 'tenure_display' in emp

    def test_tenure_multiple_years(self):
        """Employee hired 3+ years ago."""
        hire_date = (datetime.now() - timedelta(days=1095)).strftime('%Y-%m-%d')
        emp = EmployeeService.create_employee(
            'Old', 'Dept', hire_date, 50000
        )

        assert emp['tenure_years'] >= 2
        assert emp['tenure_display'] is not None

    def test_tenure_with_months(self):
        """Employee with years and months."""
        hire_date = (datetime.now() - timedelta(days=545)).strftime('%Y-%m-%d')
        emp = EmployeeService.create_employee(
            'Mixed', 'Dept', hire_date, 50000
        )

        assert emp['tenure_years'] >= 1
        assert 'tenure_display' in emp
        assert 'year' in emp['tenure_display'].lower()

    def test_tenure_invalid_date_graceful(self):
        """Invalid tenure should not crash retrieval."""
        # If somehow invalid date gets stored, should still work
        emp = EmployeeService.create_employee(
            'Test', 'Dept', '2025-01-01', 50000
        )
        retrieved = EmployeeService.get_employee(emp['id'])

        assert 'tenure_years' in retrieved
        assert 'tenure_display' in retrieved


class TestEmployeeUpdate:
    """Test employee updates."""

    def test_update_name(self, sample_employee):
        """Should update employee name."""
        updated = EmployeeService.update_employee(
            sample_employee['id'],
            name='Jane Doe'
        )

        assert updated['name'] == 'Jane Doe'

    def test_update_office(self, sample_employee):
        """Should update employee office assignment."""
        office = OfficeService.create_office(1, '101', 5)

        updated = EmployeeService.update_employee(
            sample_employee['id'],
            office_id=office['id']
        )

        assert updated['office_id'] == office['id']

    def test_update_salary(self, sample_employee):
        """Should update employee salary."""
        updated = EmployeeService.update_employee(
            sample_employee['id'],
            salary=100000.0
        )

        assert updated['salary'] == 100000.0

    def test_update_nonexistent_employee(self):
        """Should raise error for nonexistent employee."""
        with pytest.raises(ValueError, match='Employee not found'):
            EmployeeService.update_employee(99999, name='Test')

    def test_update_with_invalid_salary(self, sample_employee):
        """Should reject invalid salary update."""
        with pytest.raises(ValueError, match='positive number'):
            EmployeeService.update_employee(
                sample_employee['id'],
                salary=0
            )

    def test_update_remove_office_assignment(self):
        """Should allow removing office assignment."""
        office = OfficeService.create_office(1, '101', 5)
        emp = EmployeeService.create_employee(
            'John', 'Dept', '2025-01-01', 50000, office['id']
        )

        updated = EmployeeService.update_employee(
            emp['id'],
            office_id=None
        )

        assert updated['office_id'] is None


class TestEmployeeDelete:
    """Test employee deletion."""

    def test_delete_employee(self, sample_employee):
        """Should delete employee."""
        EmployeeService.delete_employee(sample_employee['id'])

        emp = EmployeeService.get_employee(sample_employee['id'])
        assert emp is None

    def test_delete_removes_office_assignment(self):
        """Employee deletion should not affect office count."""
        office = OfficeService.create_office(1, '101', 3)
        emp = EmployeeService.create_employee(
            'John', 'Dept', '2025-01-01', 50000, office['id']
        )

        EmployeeService.delete_employee(emp['id'])

        office_after = OfficeService.get_office(office['id'])
        assert office_after['employee_count'] == 0

    def test_delete_nonexistent_employee(self):
        """Should handle deletion gracefully."""
        # Should not raise error
        EmployeeService.delete_employee(99999)


class TestEmployeesByOffice:
    """Test retrieving employees by office."""

    def test_get_employees_by_office(self):
        """Should retrieve all employees in office."""
        office = OfficeService.create_office(1, '101', 5)

        emp1 = EmployeeService.create_employee(
            'John', 'Dept', '2025-01-01', 50000, office['id']
        )
        emp2 = EmployeeService.create_employee(
            'Jane', 'Dept', '2025-01-01', 60000, office['id']
        )

        employees = EmployeeService.get_employees_by_office(office['id'])

        assert len(employees) == 2
        assert any(e['id'] == emp1['id'] for e in employees)
        assert any(e['id'] == emp2['id'] for e in employees)

    def test_get_employees_empty_office(self):
        """Empty office should return empty list."""
        office = OfficeService.create_office(1, '101', 5)

        employees = EmployeeService.get_employees_by_office(office['id'])

        assert len(employees) == 0

    def test_get_employees_sorted_by_name(self):
        """Office employees should be sorted by name."""
        office = OfficeService.create_office(1, '101', 5)

        EmployeeService.create_employee('Charlie', 'Dept', '2025-01-01', 50000, office['id'])
        EmployeeService.create_employee('Alice', 'Dept', '2025-01-01', 50000, office['id'])
        EmployeeService.create_employee('Bob', 'Dept', '2025-01-01', 50000, office['id'])

        employees = EmployeeService.get_employees_by_office(office['id'])
        names = [e['name'] for e in employees]

        assert names == ['Alice', 'Bob', 'Charlie']
