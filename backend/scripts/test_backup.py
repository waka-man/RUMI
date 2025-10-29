#!/usr/bin/env python
"""
Test the automatic backup mechanism
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app

# Import the backup function from migrate_dev_db
sys.path.insert(0, os.path.dirname(__file__))
from migrate_dev_db import create_backup

def test_backup():
    """Test backup creation"""
    print("=" * 60)
    print("TESTING AUTOMATIC BACKUP MECHANISM")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        print(f"\nDatabase URI: {db_uri}")
        
        print("\n🔄 Testing backup creation...")
        success, backup_file, error = create_backup(db_uri)
        
        if success:
            print(f"\n✅ Backup test PASSED!")
            print(f"   Backup created: {backup_file}")
            
            # Check file exists
            import os
            if os.path.exists(backup_file):
                size_mb = os.path.getsize(backup_file) / (1024 * 1024)
                print(f"   File size: {size_mb:.2f} MB")
                print(f"\n💡 You can safely delete this test backup:")
                print(f"   rm {backup_file}")
            else:
                print(f"\n⚠️  Backup file not found at: {backup_file}")
                return False
        else:
            print(f"\n❌ Backup test FAILED!")
            print(f"   Error: {error}")
            print("\n💡 Possible reasons:")
            print("   - pg_dump not installed")
            print("   - Database credentials incorrect")
            print("   - PostgreSQL not running")
            print("   - Permission issues")
            return False
        
        print("\n" + "=" * 60)
        print("✅ Backup mechanism is working correctly!")
        print("=" * 60)
        return True

if __name__ == '__main__':
    try:
        success = test_backup()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
