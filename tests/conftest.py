"""Pytest configuration and shared fixtures."""

import pytest
import tempfile
import os
from datetime import datetime, timedelta


@pytest.fixture(scope='function', autouse=True)
def app():
    """Create Flask app with fresh SQLite database for each test."""
    # Create a temporary database file
    db_fd, db_path = tempfile.mkstemp()

    # Directly patch DB_PATH in the database module
    import database.db as db_module
    db_module.DB_PATH = db_path

    from app import create_app
    app = create_app()
    app.config['TESTING'] = True

    # Initialize test database with fresh schema
    with app.app_context():
        db_module.init_db()

    yield app

    # Restore and clean up
    db_module.DB_PATH = os.path.join(os.path.dirname(db_module.__file__), '..', 'employees_offices.db')
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """Test client for the Flask app."""
    return app.test_client()


@pytest.fixture
def sample_office():
    """Create a sample office for testing."""
    from services.office_service import OfficeService
    office = OfficeService.create_office(
        floor=1,
        room_number='101',
        capacity=5
    )
    return office


@pytest.fixture
def sample_employee():
    """Create a sample employee for testing."""
    from services.employee_service import EmployeeService
    hire_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    employee = EmployeeService.create_employee(
        name='John Doe',
        department='Engineering',
        hire_date=hire_date,
        salary=50000.0,
        office_id=None
    )
    return employee


@pytest.fixture
def sample_office_with_employees():
    """Create an office with multiple pre-assigned employees."""
    from services.office_service import OfficeService
    from services.employee_service import EmployeeService

    office = OfficeService.create_office(
        floor=2,
        room_number='202',
        capacity=3
    )

    # Create and assign 2 employees
    employee_ids = []
    for i in range(2):
        hire_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        emp = EmployeeService.create_employee(
            name=f'Employee {i+1}',
            department='Engineering',
            hire_date=hire_date,
            salary=50000.0,
            office_id=None
        )
        employee_ids.append(emp['id'])

    OfficeService.assign_employees(office['id'], employee_ids)

    return office, employee_ids
