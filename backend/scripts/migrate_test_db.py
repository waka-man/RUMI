#!/usr/bin/env python
"""
Script to run migrations on the test database
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app import create_app, db
from flask_migrate import upgrade

def run_test_migration():
    """Run migration on test database"""
    print("Creating test app with testing config...")
    app = create_app('testing')
    
    with app.app_context():
        print(f"Connected to: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print("\nRunning migrations...")
        
        # Change to backend directory (alembic needs to be run from here)
        os.chdir(backend_dir)
        
        # Run upgrade
        try:
            upgrade()
            print("\n✅ Migration completed successfully!")
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            raise
        
        # Verify new columns exist
        print("\nVerifying new columns in users table...")
        result = db.session.execute(db.text("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'users'
            ORDER BY ordinal_position
        """))
        
        print("\nUsers table structure:")
        for row in result:
            print(f"  - {row[0]}: {row[1]} (nullable: {row[2]})")
        
        print("\n✅ Verification complete!")

if __name__ == '__main__':
    run_test_migration()
