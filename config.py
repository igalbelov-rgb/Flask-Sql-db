"""Configuration file for the Flask application."""

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database configuration
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'employees_offices.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Flask configuration
DEBUG = True
TESTING = False
# Use environment variable for secret key - generate a secure one for production
# Run: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-not-for-production')

# Application settings
ITEMS_PER_PAGE = 20
