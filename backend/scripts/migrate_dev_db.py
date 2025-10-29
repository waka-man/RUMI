#!/usr/bin/env python
"""
Apply user profile migration to development database
Includes automatic backup and safety checks
"""
import sys
import os
import subprocess
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from flask_migrate import upgrade


def create_backup(db_uri):
    """
    Create an automatic backup of the database
    Returns: tuple (success, backup_file_path, error_message)
    """
    print("\n🔄 Creating automatic database backup...")
    
    try:
        # Parse database URI to get connection details
        # Format: postgresql://user:password@host:port/database
        # Or: postgresql://host:port/database (no credentials)
        # Or: postgresql://host/database (no port or credentials)
        if not db_uri.startswith('postgresql://'):
            return False, None, "Only PostgreSQL databases are supported for auto-backup"
        
        # Remove postgresql:// prefix
        uri_without_prefix = db_uri.replace('postgresql://', '')
        
        # Parse components
        db_user = None
        db_password = None
        
        if '@' in uri_without_prefix:
            # Has credentials
            credentials, location = uri_without_prefix.split('@', 1)
            if ':' in credentials:
                db_user, db_password = credentials.split(':', 1)
            else:
                db_user = credentials
                db_password = None
        else:
            # No credentials in URI - will use system default or environment
            location = uri_without_prefix
            db_user = os.environ.get('USER', 'postgres')  # Use current user or postgres
            db_password = None
        
        # Parse host, port, and database name
        if '/' in location:
            host_port, db_name = location.split('/', 1)
            # Remove any query parameters
            if '?' in db_name:
                db_name = db_name.split('?')[0]
            
            if ':' in host_port:
                db_host, db_port = host_port.split(':', 1)
            else:
                db_host = host_port
                db_port = '5433'  # Default port for development
        else:
            return False, None, "Cannot parse database name from URI"
        
        # If host is empty or localhost variants
        if not db_host or db_host in ['localhost', '127.0.0.1']:
            db_host = 'localhost'
        
        # Create backups directory if it doesn't exist
        backup_dir = Path(__file__).parent.parent.parent / 'backups'
        backup_dir.mkdir(exist_ok=True)
        
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = backup_dir / f'backup_before_profile_migration_{timestamp}.sql'
        
        print(f"   Database: {db_name}")
        print(f"   Host: {db_host}:{db_port}")
        print(f"   User: {db_user}")
        print(f"   Backup file: {backup_file}")
        
        # Prepare pg_dump command
        env = os.environ.copy()
        if db_password:
            env['PGPASSWORD'] = db_password
        
        # For localhost on non-standard port, we need to specify -h and -p
        # For standard port (5432), we can use Unix socket
        if db_host in ['localhost', '127.0.0.1'] and db_port == '5432':
            # Use Unix socket connection (peer auth) for standard port
            cmd = [
                'pg_dump',
                '-U', db_user,
                '-F', 'c',  # Custom format (compressed and allows selective restore)
                '-f', str(backup_file),
                db_name
            ]
        else:
            # Use TCP/IP connection for non-standard ports or remote hosts
            cmd = [
                'pg_dump',
                '-h', db_host,
                '-p', db_port,
                '-U', db_user,
                '-F', 'c',  # Custom format (compressed and allows selective restore)
                '-f', str(backup_file),
                db_name
            ]
        
        # Run pg_dump
        result = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Check file was created and has content
            if backup_file.exists() and backup_file.stat().st_size > 0:
                size_mb = backup_file.stat().st_size / (1024 * 1024)
                print(f"\n   ✅ Backup created successfully!")
                print(f"   📁 Size: {size_mb:.2f} MB")
                print(f"   📂 Location: {backup_file}")
                return True, str(backup_file), None
            else:
                return False, None, "Backup file is empty or not created"
        else:
            error_msg = result.stderr if result.stderr else "Unknown error"
            return False, None, f"pg_dump failed: {error_msg}"
    
    except Exception as e:
        return False, None, str(e)


def restore_instructions(backup_file):
    """Print instructions for restoring from backup"""
    print(f"""
    
    📋 TO RESTORE FROM THIS BACKUP:
    
    Method 1 - Full restore (replaces entire database):
    pg_restore -h localhost -U your_user -d your_database -c {backup_file}
    
    Method 2 - Selective restore:
    pg_restore -h localhost -U your_user -d your_database -t users {backup_file}
    
    Method 3 - Create new database from backup:
    createdb restored_db
    pg_restore -h localhost -U your_user -d restored_db {backup_file}
    """)


def run_dev_migration():
    """Run migration on development database with automatic backup"""
    print("=" * 70)
    print("⚠️  DEVELOPMENT DATABASE MIGRATION")
    print("=" * 70)
    
    # Create development app
    app = create_app('development')
    
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        print(f"\n📍 Target Database: {db_uri}")
        
        # Safety confirmation
        print("\n" + "!" * 70)
        print("⚠️  WARNING: This will modify your DEVELOPMENT database!")
        print("!" * 70)
        print("\nThis migration will add the following fields to the users table:")
        print("  - username (unique)")
        print("  - email_verified")
        print("  - email_verification_token")
        print("  - email_verification_expires")
        print("  - password_reset_token")
        print("  - password_reset_expires")
        print("  - last_password_change")
        print("  - notification_preferences (JSON)")
        print("  - profile_completed")
        
        # Automatic backup
        print("\n" + "=" * 70)
        backup_success, backup_file, backup_error = create_backup(db_uri)
        print("=" * 70)
        
        if not backup_success:
            print(f"\n⚠️  Automatic backup failed: {backup_error}")
            print("\n❓ Do you want to continue without a backup?")
            print("   This is NOT recommended for production databases!")
            
            response = input("\n⚠️  Continue WITHOUT backup? (yes/no): ").strip().lower()
            if response != 'yes':
                print("\n❌ Migration cancelled - Please create a manual backup first")
                print("\n💡 Manual backup command:")
                print("   pg_dump your_database > backup_$(date +%Y%m%d_%H%M%S).sql")
                return False
        else:
            print(f"\n✅ Automatic backup completed: {backup_file}")
            restore_instructions(backup_file)
        
        response = input("\n⚠️  Proceed with migration? (yes/no): ").strip().lower()
        
        if response != 'yes':
            print("\n❌ Migration cancelled by user")
            if backup_success:
                print(f"\n💾 Backup preserved at: {backup_file}")
            return False
        
        print("\n🚀 Starting migration...")
        print("-" * 70)
        
        try:
            # Run migration
            upgrade()
            
            print("-" * 70)
            print("\n✅ Migration completed successfully!")
            
            # Verify migration
            print("\n🔍 Verifying migration...")
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('users')]
            
            required_fields = [
                'username', 'email_verified', 'password_reset_token',
                'notification_preferences', 'profile_completed'
            ]
            
            missing = [f for f in required_fields if f not in columns]
            
            if missing:
                print(f"   ⚠️  Missing fields: {', '.join(missing)}")
                return False
            
            print("   ✓ All new fields present")
            
            # Check existing users
            from app.models import User
            user_count = User.query.count()
            print(f"\n📊 Database Status:")
            print(f"   - Total users: {user_count}")
            
            if user_count > 0:
                # Check if users were backfilled
                verified_count = User.query.filter_by(email_verified=True).count()
                completed_count = User.query.filter_by(profile_completed=True).count()
                with_prefs_count = User.query.filter(User.notification_preferences.isnot(None)).count()
                
                print(f"   - Email verified: {verified_count}")
                print(f"   - Profile completed: {completed_count}")
                print(f"   - With notification preferences: {with_prefs_count}")
                
                if verified_count == user_count and completed_count == user_count:
                    print("\n   ✓ Existing users successfully backfilled!")
                else:
                    print("\n   ⚠️  Some users may need manual updates")
            
            print("\n" + "=" * 70)
            print("✅ MIGRATION SUCCESSFUL!")
            print("=" * 70)
            
            if backup_success:
                print(f"\n� Backup Location: {backup_file}")
                print("   Keep this backup safe until you've verified the migration!")
            
            print("\n�📝 Next Steps:")
            print("   1. Test the API endpoints")
            print("   2. Update frontend to use new features")
            print("   3. Configure email service (SendGrid)")
            print("\n💡 To test endpoints, run:")
            print("   python scripts/test_endpoints_live.py")
            
            if backup_success:
                print(f"\n💡 To rollback if needed:")
                print("   cd migrations && alembic downgrade -1")
                print(f"   Or restore from backup: {backup_file}")
            
            print("=" * 70)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
            
            if backup_success:
                print("\n💾 Good news: Your backup is safe!")
                print(f"   Backup location: {backup_file}")
                restore_instructions(backup_file)
            
            print("\n⚠️  Database may be in an inconsistent state!")
            print("💡 Try to rollback with:")
            print("   cd migrations && alembic downgrade -1")
            
            if backup_success:
                print(f"\n💡 Or restore from backup if rollback fails")
            
            return False

if __name__ == '__main__':
    try:
        success = run_dev_migration()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Migration cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
