import os
import socket
import subprocess
import re
from datetime import timedelta
from dotenv import load_dotenv
from pathlib import Path

# Load .env from project root (parent of backend directory)
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=False)  # Don't let backend/.env override root .env

def get_local_ip():
    """Get primary local network IP address for development"""
    try:
        # Create a socket connection to determine which network interface is being used
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # Google DNS, doesn't actually send data
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return 'localhost'

def get_all_local_ips():
    """Get all local network IP addresses for CORS (handles multiple interfaces)"""
    ips = set()
    try:
        # Use ip command to get all IPv4 addresses
        result = subprocess.run(['ip', '-4', 'addr', 'show'], 
                              capture_output=True, text=True, timeout=2)
        matches = re.findall(r'inet (\d+\.\d+\.\d+\.\d+)', result.stdout)
        ips.update(m for m in matches if not m.startswith('127.'))
    except Exception:
        pass
    
    # Fallback to socket method if no IPs found
    if not ips:
        primary_ip = get_local_ip()
        if primary_ip != 'localhost':
            ips.add(primary_ip)
    
    return list(ips)

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://localhost/rumi_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    
    # Auto-detect local IPs for development
    _LOCAL_IP = get_local_ip()
    _ALL_LOCAL_IPS = get_all_local_ips()
    
    # CORS - Auto-include localhost and ALL detected IPs with common ports
    _default_origins = [
        'http://localhost:5173',
        'http://localhost:8080', 
        'http://localhost:3000',
        'http://localhost:5000',
        'http://127.0.0.1:5173',
        'http://127.0.0.1:5000'
    ]
    # Add all detected IPs with frontend and backend ports
    for ip in _ALL_LOCAL_IPS:
        _default_origins.extend([
            f'http://{ip}:5173',
            f'http://{ip}:5000',
            f'http://{ip}:8080',
            f'http://{ip}:3000'
        ])
    
    # For development, also add wildcard as fallback
    if os.getenv('FLASK_ENV', 'development') == 'development':
        _default_origins.append('*')
    
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', ','.join(_default_origins)).split(',')
    
    # Email Configuration
    EMAIL_ENABLED = os.getenv('EMAIL_ENABLED', 'False') == 'True'
    SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')
    SENDGRID_FROM_EMAIL = os.getenv('SENDGRID_FROM_EMAIL', 'noreply@rumi-app.com')
    SENDGRID_FROM_NAME = os.getenv('SENDGRID_FROM_NAME', 'RUMI')
    
    # Frontend URL - Use primary detected IP
    FRONTEND_URL = os.getenv('FRONTEND_URL', f'http://{_LOCAL_IP}:5173')
    
    # Application
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    PORT = int(os.getenv('PORT', 5000))

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    # Override with correct port and credentials for development
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://waka:spatni@localhost:5433/rumi_db')

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'postgresql://waka:spatni@localhost:5433/rumi_test_db'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
