#!/usr/bin/env python
"""
Test all new profile management endpoints
Run this with the Flask server running
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:5000/api/auth"
TEST_EMAIL = "testprofile@rumi.com"
TEST_PASSWORD = "TestPassword123!"
NEW_PASSWORD = "NewPassword456!"

# Store tokens
access_token = None

def print_test(title):
    """Print test header"""
    print(f"\n{'='*60}")
    print(f"TEST: {title}")
    print('='*60)

def print_response(response):
    """Print formatted response"""
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def test_register():
    """Test user registration"""
    global access_token
    print_test("1. Register New User")
    
    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "name": "Test Profile User"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=payload)
    print_response(response)
    
    if response.status_code == 201:
        data = response.json()
        access_token = data.get('access_token')
        print(f"✓ Registration successful, token: {access_token[:20]}...")
        return True
    elif response.status_code == 400 and "already registered" in response.text:
        print("⚠ User already exists, logging in instead...")
        return test_login()
    else:
        print("✗ Registration failed")
        return False

def test_login():
    """Test user login"""
    global access_token
    print_test("2. Login Existing User")
    
    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/login", json=payload)
    print_response(response)
    
    if response.status_code == 200:
        data = response.json()
        access_token = data.get('access_token')
        print(f"✓ Login successful, token: {access_token[:20]}...")
        return True
    else:
        print("✗ Login failed")
        return False

def test_get_profile():
    """Test getting user profile"""
    print_test("3. Get User Profile")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/profile", headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("✓ Profile retrieved successfully")
        return True
    else:
        print("✗ Failed to get profile")
        return False

def test_update_profile():
    """Test updating user profile"""
    print_test("4. Update User Profile")
    
    payload = {
        "username": "testprofile123",
        "name": "Updated Test User"
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.put(f"{BASE_URL}/profile", json=payload, headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("✓ Profile updated successfully")
        return True
    else:
        print("✗ Failed to update profile")
        return False

def test_update_notification_preferences():
    """Test updating notification preferences"""
    print_test("5. Update Notification Preferences")
    
    payload = {
        "expense_added": False,
        "approval_needed": True,
        "settlement_due": True,
        "password_changed": True
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.put(f"{BASE_URL}/notification-preferences", json=payload, headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("✓ Notification preferences updated successfully")
        return True
    else:
        print("✗ Failed to update notification preferences")
        return False

def test_change_password():
    """Test changing password"""
    global TEST_PASSWORD
    print_test("6. Change Password")
    
    payload = {
        "current_password": TEST_PASSWORD,
        "new_password": NEW_PASSWORD,
        "confirm_password": NEW_PASSWORD
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.put(f"{BASE_URL}/change-password", json=payload, headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("✓ Password changed successfully")
        # Update password for future tests
        TEST_PASSWORD = NEW_PASSWORD
        return True
    else:
        print("✗ Failed to change password")
        return False

def test_forgot_password():
    """Test forgot password flow"""
    print_test("7. Forgot Password Request")
    
    payload = {
        "email": TEST_EMAIL
    }
    
    response = requests.post(f"{BASE_URL}/forgot-password", json=payload)
    print_response(response)
    
    if response.status_code == 200:
        print("✓ Password reset email request sent")
        print("⚠ Check email for reset token (or database for testing)")
        return True
    else:
        print("✗ Failed to request password reset")
        return False

def test_validation():
    """Test validation errors"""
    print_test("8. Test Validation Errors")
    
    # Test weak password
    payload = {
        "current_password": TEST_PASSWORD,
        "new_password": "weak",
        "confirm_password": "weak"
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.put(f"{BASE_URL}/change-password", json=payload, headers=headers)
    print_response(response)
    
    if response.status_code == 400:
        print("✓ Validation working correctly (rejected weak password)")
        return True
    else:
        print("✗ Validation not working as expected")
        return False

def run_all_tests():
    """Run all endpoint tests"""
    print("\n" + "="*60)
    print("PROFILE MANAGEMENT API ENDPOINT TESTS")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Test Email: {TEST_EMAIL}")
    print("="*60)
    
    tests = [
        ("Register/Login", lambda: test_register() or test_login()),
        ("Get Profile", test_get_profile),
        ("Update Profile", test_update_profile),
        ("Update Notifications", test_update_notification_preferences),
        ("Change Password", test_change_password),
        ("Forgot Password", test_forgot_password),
        ("Validation", test_validation),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print("="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Backend is working correctly!")
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Check the output above.")
    
    return passed == total

if __name__ == '__main__':
    try:
        print("\n⚠️  Make sure the Flask server is running on port 5000!")
        print("   Start it with: python run.py or flask run\n")
        
        input("Press Enter to start tests...")
        
        success = run_all_tests()
        exit(0 if success else 1)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to server!")
        print("   Make sure Flask is running on http://localhost:5000")
        exit(1)
    except KeyboardInterrupt:
        print("\n\nTests cancelled by user")
        exit(1)
