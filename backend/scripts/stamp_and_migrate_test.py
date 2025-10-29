#!/usr/bin/env python
"""Stamp and migrate test database"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from flask_migrate import Migrate, stamp, upgrade
from alembic.config import Config
from alembic import command

def stamp_and_migrate():
    """Stamp database with current revision and apply new migration"""
    print("Creating test app with testing config...")
    app = create_app('testing')
    
    with app.app_context():
        print(f"Connected to: {app.config['SQLALCHEMY_DATABASE_URI']}\n")
        
        # Initialize Flask-Migrate
        migrate = Migrate(app, db, directory='migrations')
        
        # Get alembic config
        alembic_cfg = Config('migrations/alembic.ini')
        alembic_cfg.set_main_option('script_location', 'migrations')
        
        try:
            # First, stamp the database with the last migration before our new one
            # This tells Alembic that the database is already at this state
            print("Step 1: Stamping database with current state (5759b2e3e48c)...")
            stamp(revision='5759b2e3e48c')
            print("✓ Database stamped successfully\n")
            
            # Now upgrade to the new migration
            print("Step 2: Applying new migration (f1a2b3c4d5e6 - add user profile fields)...")
            upgrade(revision='f1a2b3c4d5e6')
            print("✓ Migration applied successfully\n")
            
            # Verify the migration
            print("Step 3: Verifying migration...")
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('users')]
            
            new_fields = ['username', 'email_verified', 'password_reset_token', 
                          'password_reset_expires', 'email_verification_token',
                          'email_verification_expires', 'last_password_change',
                          'notification_preferences', 'profile_completed']
            
            found = [f for f in new_fields if f in columns]
            missing = [f for f in new_fields if f not in columns]
            
            print(f"✓ Found {len(found)} new fields: {', '.join(found)}")
            if missing:
                print(f"⚠ Missing fields: {', '.join(missing)}")
                return False
            
            print("\n✅ Migration completed successfully!")
            print("\nNew user table columns:")
            for col in columns:
                print(f"  - {col}")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = stamp_and_migrate()
    sys.exit(0 if success else 1)
