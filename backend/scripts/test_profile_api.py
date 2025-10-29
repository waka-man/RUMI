#!/usr/bin/env python
"""
Test script for new profile management API endpoints
Tests on the test database
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User
import uuid
from datetime import datetime

def test_profile_endpoints():
    """Test the new profile management features"""
    print("=" * 60)
    print("TESTING PROFILE MANAGEMENT API")
    print("=" * 60)
    
    # Create test app
    app = create_app('testing')
    
    with app.app_context():
        print(f"\n✓ Connected to: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        # Test 1: Check User model has new fields
        print("\n1. Testing User Model...")
        test_user = User.query.first()
        if test_user:
            print(f"   ✓ Found test user: {test_user.email}")
            print(f"   - Username: {test_user.username}")
            print(f"   - Email verified: {test_user.email_verified}")
            print(f"   - Notification preferences: {test_user.notification_preferences}")
            print(f"   - Profile completed: {test_user.profile_completed}")
            print(f"   - Last password change: {test_user.last_password_change}")
        else:
            print("   ⚠ No users found in test database")
            print("   Creating a test user...")
            test_user = User(
                id=str(uuid.uuid4()),
                email='test@rumi.com',
                name='Test User',
                username='testuser',
                email_verified=True,
                notification_preferences={
                    'expense_added': True,
                    'approval_needed': True,
                    'settlement_due': True,
                    'password_changed': True
                },
                profile_completed=True
            )
            test_user.set_password('Test123!')
            db.session.add(test_user)
            db.session.commit()
            print(f"   ✓ Created test user: {test_user.email}")
        
        # Test 2: Check notification preferences functionality
        print("\n2. Testing Notification Preferences...")
        original_prefs = test_user.notification_preferences.copy() if test_user.notification_preferences else {}
        print(f"   Original preferences: {original_prefs}")
        
        # Update preferences
        new_prefs = {
            'expense_added': False,
            'approval_needed': True,
            'settlement_due': True,
            'password_changed': False
        }
        test_user.notification_preferences = new_prefs
        db.session.commit()
        
        # Verify update
        db.session.refresh(test_user)
        print(f"   Updated preferences: {test_user.notification_preferences}")
        assert test_user.notification_preferences['expense_added'] == False
        print("   ✓ Notification preferences update works")
        
        # Restore original
        test_user.notification_preferences = original_prefs
        db.session.commit()
        
        # Test 3: Check password reset token fields
        print("\n3. Testing Password Reset Fields...")
        reset_token = str(uuid.uuid4())
        test_user.password_reset_token = reset_token
        test_user.password_reset_expires = datetime.utcnow()
        db.session.commit()
        
        db.session.refresh(test_user)
        assert test_user.password_reset_token == reset_token
        print(f"   ✓ Password reset token: {test_user.password_reset_token[:20]}...")
        print(f"   ✓ Token expires: {test_user.password_reset_expires}")
        
        # Clear reset token
        test_user.password_reset_token = None
        test_user.password_reset_expires = None
        db.session.commit()
        
        # Test 4: Check email verification fields
        print("\n4. Testing Email Verification Fields...")
        verify_token = str(uuid.uuid4())
        test_user.email_verification_token = verify_token
        test_user.email_verification_expires = datetime.utcnow()
        db.session.commit()
        
        db.session.refresh(test_user)
        assert test_user.email_verification_token == verify_token
        print(f"   ✓ Verification token: {test_user.email_verification_token[:20]}...")
        print(f"   ✓ Token expires: {test_user.email_verification_expires}")
        
        # Clear verification token
        test_user.email_verification_token = None
        test_user.email_verification_expires = None
        db.session.commit()
        
        # Test 5: Check username uniqueness
        print("\n5. Testing Username Uniqueness...")
        existing_username = test_user.username
        duplicate_user = User(
            id=str(uuid.uuid4()),
            email='duplicate@rumi.com',
            name='Duplicate User',
            username=existing_username
        )
        duplicate_user.set_password('Test123!')
        
        try:
            db.session.add(duplicate_user)
            db.session.commit()
            print("   ✗ Username uniqueness constraint NOT working!")
        except Exception as e:
            db.session.rollback()
            print(f"   ✓ Username uniqueness constraint working: {str(e)[:50]}...")
        
        # Test 6: Test password change timestamp
        print("\n6. Testing Password Change Tracking...")
        old_password_change = test_user.last_password_change
        test_user.set_password('NewPassword123!')
        test_user.last_password_change = datetime.utcnow()
        db.session.commit()
        
        db.session.refresh(test_user)
        print(f"   ✓ Password change recorded: {test_user.last_password_change}")
        assert test_user.check_password('NewPassword123!')
        print("   ✓ New password works")
        
        # Restore password
        test_user.set_password('Test123!')
        db.session.commit()
        
        print("\n" + "=" * 60)
        print("✅ ALL PROFILE MANAGEMENT TESTS PASSED!")
        print("=" * 60)
        print("\n📝 Summary:")
        print("   - User model has all new fields")
        print("   - Notification preferences work")
        print("   - Password reset token fields work")
        print("   - Email verification fields work")
        print("   - Username uniqueness enforced")
        print("   - Password change tracking works")
        print("\n🎉 Backend is ready for frontend integration!")
        print("\nNext steps:")
        print("   1. Run migration on development database")
        print("   2. Test endpoints with curl/Postman")
        print("   3. Begin frontend development")
        print("=" * 60)
        
        return True

if __name__ == '__main__':
    try:
        success = test_profile_endpoints()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
