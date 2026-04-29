import sqlite3
import os

# Database file path (can be overridden via TEST_DB_PATH env var for testing)
DB_PATH = os.environ.get('TEST_DB_PATH') or os.path.join(os.path.dirname(__file__), '..', 'employees_offices.db')

def get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn

def init_db():
    """Initialize the database with schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create offices table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS offices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            floor INTEGER NOT NULL,
            room_number TEXT NOT NULL UNIQUE,
            capacity INTEGER NOT NULL CHECK(capacity > 0),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create employees table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            hire_date DATE NOT NULL,
            salary REAL NOT NULL CHECK(salary > 0),
            office_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(office_id) REFERENCES offices(id) ON DELETE SET NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def execute_query(query, params=None, fetch_one=False):
    """Execute a database query and return results."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if query.strip().upper().startswith('SELECT'):
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid if 'INSERT' in query.upper() else None
        
        return result
    finally:
        conn.close()

def execute_many(query, params_list):
    """Execute multiple database operations in one transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.executemany(query, params_list)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
