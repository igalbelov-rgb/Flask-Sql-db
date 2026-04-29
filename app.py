"""Main Flask application entry point."""

from flask import Flask, render_template
from database.db import init_db
from routes.office_routes import office_bp
from routes.employee_routes import employee_bp

def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object('config')
    
    # Initialize database
    init_db()
    
    # Register blueprints
    app.register_blueprint(office_bp)
    app.register_blueprint(employee_bp)
    
    # Home route
    @app.route('/')
    def index():
        """Home page."""
        from services.office_service import OfficeService
        from services.employee_service import EmployeeService
        
        # Get stats for dashboard
        offices = OfficeService.get_all_offices()
        employees = EmployeeService.get_all_employees()
        
        stats = {
            'total_offices': len(offices),
            'total_employees': len(employees),
            'empty_offices': len([o for o in offices if o['employee_count'] == 0]),
            'over_capacity_offices': len([o for o in offices if o['status'] == 'over_capacity'])
        }
        
        return render_template('index.html', stats=stats)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', error_code=404, error_message='Page not found'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('error.html', error_code=500, error_message='Internal server error'), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
