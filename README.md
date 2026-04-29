# Employees & Offices Dashboard

A Flask-based web application for managing office spaces and employee assignments with capacity tracking and tenure calculation.

## Features

- **Office Management**: Create, view, edit, and delete office spaces
- **Employee Management**: Manage employee records with hire dates and departments
- **Capacity Tracking**: Real-time monitoring of office occupancy with visual status indicators
- **Bulk Assignment**: Assign multiple employees to offices with automatic capacity validation
- **Tenure Calculation**: Automatic calculation of employee tenure in years and months
- **Filtering & Sorting**: Filter offices by status (empty, available, over-capacity) and sort employees by various criteria

## Tech Stack

- **Backend**: Flask 3.1.3 (Python)
- **Database**: SQLite with parameterized queries
- **Frontend**: HTML Templates with Jinja2
- **Testing**: pytest with 67 comprehensive tests

## Project Structure

```
.
├── app.py                 # Flask application entry point
├── config.py             # Application configuration
├── requirements.txt      # Python dependencies
├── database/
│   ├── db.py            # Database connection and queries
│   └── models.py        # Office and Employee data models
├── services/
│   ├── office_service.py    # Business logic for offices
│   └── employee_service.py  # Business logic for employees
├── routes/
│   ├── office_routes.py     # Office API endpoints
│   └── employee_routes.py   # Employee API endpoints
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── error.html
│   ├── offices/
│   └── employees/
├── static/              # CSS and static assets
└── tests/               # Test suite
    ├── conftest.py
    ├── test_office_service.py
    └── test_employee_service.py
```

## Installation & Setup

### Prerequisites

- Python 3.10+
- pip

### Installation Steps

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set environment variables (optional but recommended for production):
   ```bash
   export SECRET_KEY="your-secure-secret-key-here"  # Generate with: python -c "import secrets; print(secrets.token_hex(32))"
   export FLASK_ENV=production
   ```

5. Run the application:
   ```bash
   python app.py
   ```

6. Open browser at `http://localhost:5000`

## Usage

### Dashboard
- View summary statistics: total offices, employees, empty offices, and over-capacity alerts

### Office Management
- **List Offices**: View all offices with occupancy status (empty, available, full, over-capacity)
- **Filter Offices**: Show only empty, available, or over-capacity offices
- **Add Office**: Create new offices with floor, room number, and capacity
- **Edit Office**: Modify office details
- **Delete Office**: Remove offices (employees are unassigned automatically)
- **Assign Employees**: Bulk assign employees to offices with capacity validation

### Employee Management
- **List Employees**: View all employees with tenure and office assignment
- **Sort Employees**: Sort by name, hire date, salary, or department
- **Add Employee**: Create employee records with name, department, hire date, salary, and optional office
- **Edit Employee**: Update employee details or reassign to different office
- **Delete Employee**: Remove employee records

### Capacity Validation
- System prevents assigning employees beyond office capacity
- Visual indicators for over-capacity offices (red highlighting)
- Available slots calculation for each office

## Data Validation

### Office Constraints
- Floor: 0-50 range
- Room number: Required, max 10 characters
- Capacity: Positive integer

### Employee Constraints
- Name: 2-100 characters
- Department: Required, max 50 characters
- Hire date: YYYY-MM-DD format
- Salary: Positive number, max 1,000,000

## Testing

Run the test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=services --cov=database

# Run specific test file
pytest tests/test_office_service.py -v
pytest tests/test_employee_service.py -v
```

### Test Coverage
- **Office Service Tests (35 tests)**: Creation, retrieval, filtering, updates, deletion, bulk assignment, capacity validation
- **Employee Service Tests (32 tests)**: Creation, retrieval, sorting, tenure calculation, updates, deletion

## Security Features

- SQL Injection Prevention: All queries use parameterized statements
- Input Validation: Server-side validation for all user inputs
- XSS Protection: Jinja2 auto-escaping in templates
- Type Conversion Handling: Safe handling of numeric inputs with user-friendly error messages

## Performance Considerations

- Database queries use appropriate indexes via primary keys
- JOIN queries for efficient employee-office relationship retrieval
- Static files served efficiently in production with proper web server configuration

## Deployment Notes

### Production Checklist

1. **Set secure SECRET_KEY**:
   ```bash
   export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
   ```

2. **Disable debug mode** in `config.py`:
   ```python
   DEBUG = False
   ```

3. **Use a production WSGI server** (e.g., Gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 "app:create_app()"
   ```

4. **Database**: SQLite is suitable for small deployments. For larger deployments, consider migrating to PostgreSQL.

5. **Static Files**: Configure a web server (Nginx/Apache) to serve static files directly.

## API Endpoints

### Offices
- `GET /offices` - List all offices (optional `filter` param: empty, available, over_capacity)
- `GET /offices/<id>` - View office details
- `POST /offices/add` - Create new office
- `POST /offices/<id>/edit` - Update office
- `POST /offices/<id>/delete` - Delete office
- `GET/POST /offices/<id>/assign` - Bulk assign employees

### Employees
- `GET /employees` - List all employees (optional `sort` param: name, hire_date, salary, department)
- `GET /employees/<id>` - View employee details
- `POST /employees/add` - Create new employee
- `POST /employees/<id>/edit` - Update employee
- `POST /employees/<id>/delete` - Delete employee

## Development

### Adding New Features

1. Create/extend models in `database/models.py`
2. Add business logic in `services/`
3. Add routes in `routes/`
4. Create templates in `templates/`
5. Write tests in `tests/`

### Database Schema

```sql
-- Offices table
CREATE TABLE offices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    floor INTEGER NOT NULL,
    room_number TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employees table
CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    hire_date DATE NOT NULL,
    salary REAL NOT NULL CHECK(salary > 0),
    office_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(office_id) REFERENCES offices(id) ON DELETE SET NULL
);
```

## License

This project is for educational purposes.

## Troubleshooting

### Common Issues

1. **Database errors**: Delete `employees_offices.db` and restart - it will be recreated
2. **Port already in use**: Change port in `app.py`: `app.run(debug=True, port=5001)`
3. **Permission errors**: Ensure write permissions in project directory for database file
