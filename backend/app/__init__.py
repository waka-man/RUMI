from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    # Debug: Print CORS origins
    print(f"\n🔒 CORS Configuration:")
    print(f"   Total origins: {len(app.config['CORS_ORIGINS'])}")
    for i, origin in enumerate(app.config['CORS_ORIGINS'][:15], 1):
        print(f"   {i}. {origin}")
    if len(app.config['CORS_ORIGINS']) > 15:
        print(f"   ... and {len(app.config['CORS_ORIGINS']) - 15} more\n")
    
    # Configure CORS with wildcard pattern for development
    CORS(app, 
         resources={r"/api/*": {
             "origins": app.config['CORS_ORIGINS'],
             "supports_credentials": True
         }},
         allow_headers=["Content-Type", "Authorization"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
         expose_headers=["Content-Type", "Authorization"],
         max_age=3600
    )
    
    # Register blueprints
    from app.routes import auth, expenses, households, settlements
    app.register_blueprint(auth.bp)
    app.register_blueprint(expenses.bp)
    app.register_blueprint(households.bp)
    app.register_blueprint(settlements.bp)
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'message': 'RUMI API is running'}, 200
    
    return app
