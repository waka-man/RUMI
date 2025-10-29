#!/usr/bin/env python
"""Check migration status for test database"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from flask_migrate import Migrate, current, stamp
from alembic import command
from alembic.config import Config

def check_migration_status():
    """Check current migration status"""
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
            # Check current revision
            print("Checking current migration revision...")
            from alembic.script import ScriptDirectory
            from alembic.runtime.migration import MigrationContext
            
            script = ScriptDirectory.from_config(alembic_cfg)
            
            # Get current revision from database
            with db.engine.connect() as connection:
                context = MigrationContext.configure(connection)
                current_rev = context.get_current_revision()
                
                if current_rev:
                    print(f"✓ Current revision: {current_rev}")
                else:
                    print("⚠ No migration revision found in database")
                
                # Get all available revisions
                print("\nAvailable migrations:")
                for revision in script.walk_revisions():
                    marker = "→" if revision.revision == current_rev else " "
                    print(f"  {marker} {revision.revision}: {revision.doc}")
                
                # Check if tables exist
                print("\nChecking tables...")
                inspector = db.inspect(db.engine)
                tables = inspector.get_table_names()
                print(f"✓ Found {len(tables)} tables: {', '.join(tables)}")
                
                # Check if users table has new columns
                if 'users' in tables:
                    columns = [col['name'] for col in inspector.get_columns('users')]
                    print(f"\nUsers table columns: {', '.join(columns)}")
                    
                    new_fields = ['username', 'email_verified', 'password_reset_token', 
                                  'notification_preferences', 'profile_completed']
                    missing = [f for f in new_fields if f not in columns]
                    
                    if missing:
                        print(f"\n⚠ Missing new fields: {', '.join(missing)}")
                        print("\n→ Need to run migration: add_user_profile_fields")
                    else:
                        print("\n✓ All new user profile fields already exist")
                
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True

if __name__ == '__main__':
    success = check_migration_status()
    sys.exit(0 if success else 1)
