#!/usr/bin/env python3
"""
Test script for Settlement Workflow API endpoints
Tests all 8 settlement endpoints with real data
"""

import requests
import json
from datetime import datetime, timedelta, date

# Configuration
BASE_URL = 'http://localhost:5000/api'
TEST_EMAIL = 'testprofile@rumi.com'
TEST_PASSWORD = 'NewPassword456!'
    

# Global variables
access_token = None
household_id = None
user_id = None
settlement_id = None

def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def print_test(test_name, passed, details=None):
    """Print test result"""
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"   {details}")

def get_payer_token():
    """Login and get access token"""
    global access_token, user_id
    print_section("AUTHENTICATION")
    
    response = requests.post(f"{BASE_URL}/auth/login", json={
        'email': TEST_EMAIL,
        'password': TEST_PASSWORD
    })
    
    if response.status_code == 200:
        data = response.json()
        access_token = data['access_token']
        user_id = data['user']['id']
        print_test("Login successful", True, f"User ID: {user_id}")
        return True
    else:
        print_test("Login failed", False, response.text)
        return False

def get_receiver_token():
    """Get token for receiver user"""
    global receiver_token
    response = requests.post(f"{BASE_URL}/auth/login", json={
        'email': 'test2@example.com',
        'password': 'password123'
    })

    if response.status_code == 200:
        data = response.json()
        receiver_token = data['access_token']
        print_test("Receiver login successful", True)
        return True
    else:
        print_test("Receiver login failed", False, response.text)
        return False

def get_headers(auth_token=None):
    """Get headers with auth token"""
    if auth_token is None:
        auth_token = access_token
    return {
        'Authorization': f'Bearer {auth_token}',
        'Content-Type': 'application/json'
    }

def get_household():
    """Get first household for testing"""
    global household_id
    response = requests.get(f"{BASE_URL}/households", headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        if data['households']:
            household_id = data['households'][0]['id']
            print_test("Got household", True, f"Household ID: {household_id}")
            return True
    
    print_test("Failed to get household", False)
    return False

def test_get_balances():
    """Test GET /api/settlements/balances"""
    print_section("TEST 1: Get Balances")
    
    # Test without filters
    response = requests.get(
        f"{BASE_URL}/settlements/balances",
        params={'household_id': household_id},
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Get balances (no filters)", True, 
                  f"Found {len(data.get('balances', {}))} users")
        print(f"   Total owed: R₣{data.get('total_owed', 0)}")
        print(f"   Total owed to you: R₣{data.get('total_owed_to_you', 0)}")
        print(f"   Settlement suggestions: {len(data.get('settlements', []))}")
    else:
        print_test("Get balances (no filters)", False, response.text)
    
    # Test with date filters
    date_from = (date.today() - timedelta(days=30)).isoformat()
    date_to = date.today().isoformat()
    
    response = requests.get(
        f"{BASE_URL}/settlements/balances",
        params={
            'household_id': household_id,
            'date_from': date_from,
            'date_to': date_to
        },
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Get balances (with date filter)", True,
                  f"Period: {data.get('period', {})}")
    else:
        print_test("Get balances (with date filter)", False, response.text)
    
    return passed

def test_create_settlement():
    """Test POST /api/settlements/"""
    global settlement_id
    print_section("TEST 2: Create Settlement")
    
    # First get household members to create settlement between them
    response = requests.get(
        f"{BASE_URL}/households/{household_id}/members",
        headers=get_headers()
    )
    
    if response.status_code != 200:
        print_test("Failed to get household members", False)
        return False
    
    members = response.json()['members']
    if len(members) < 2:
        print_test("Need at least 2 members", False, "Create another user first")
        return False
    
    from_user = members[0]['user_id']
    to_user = members[1]['user_id']
    
    # Create settlement
    settlement_data = {
        'household_id': household_id,
        'from_user': from_user,
        'to_user': to_user,
        'amount': '50.00',
        'period_start': (date.today() - timedelta(days=7)).isoformat(),
        'period_end': date.today().isoformat(),
        'payment_method': 'bank_transfer',
        'notes': 'Test settlement for groceries'
    }
    
    response = requests.post(
        f"{BASE_URL}/settlements/",
        json=settlement_data,
        headers=get_headers()
    )
    
    passed = response.status_code == 201
    if passed:
        data = response.json()
        settlement_id = data['settlement']['id']
        print_test("Create settlement", True, f"Settlement ID: {settlement_id}")
        print(f"   From: {from_user}")
        print(f"   To: {to_user}")
        print(f"   Amount: R₣{settlement_data['amount']}")
        print(f"   Status: {data['settlement']['status']}")
    else:
        print_test("Create settlement", False, response.text)
    
    return passed

def test_mark_paid():
    """Test PUT /api/settlements/<id>/mark-paid"""
    print_section("TEST 3: Mark Settlement as Paid")
    
    if not settlement_id:
        print_test("No settlement to mark paid", False, "Create settlement first")
        return False
    
    mark_paid_data = {
        'payment_method': 'bank_transfer',
        'payment_reference': 'TXN123456789',
        'notes': 'Paid via bank transfer on ' + datetime.now().strftime('%Y-%m-%d')
    }
    
    response = requests.put(
        f"{BASE_URL}/settlements/{settlement_id}/mark-paid",
        json=mark_paid_data,
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Mark as paid", True, f"New status: {data['settlement']['status']}")
        print(f"   Payment method: {data['settlement']['payment_method']}")
        print(f"   Reference: {data['settlement']['payment_reference']}")
    else:
        print_test("Mark as paid", False, response.text)
    
    return passed

def test_add_comment():
    """Test POST /api/settlements/<id>/comments"""
    print_section("TEST 4: Add Comment to Settlement")
    
    if not settlement_id:
        print_test("No settlement to comment on", False)
        return False
    
    comment_data = {
        'comment': 'Payment confirmed. Thank you!'
    }
    
    response = requests.post(
        f"{BASE_URL}/settlements/{settlement_id}/comments",
        json=comment_data,
        headers=get_headers()
    )
    
    passed = response.status_code == 201
    if passed:
        data = response.json()
        print_test("Add comment", True, f"Comment ID: {data['comment']['id']}")
        print(f"   Comment: {data['comment']['comment']}")
    else:
        print_test("Add comment", False, response.text)
    
    return passed

def test_get_comments():
    """Test GET /api/settlements/<id>/comments"""
    print_section("TEST 5: Get Settlement Comments")
    
    if not settlement_id:
        print_test("No settlement to get comments for", False)
        return False
    
    response = requests.get(
        f"{BASE_URL}/settlements/{settlement_id}/comments",
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Get comments", True, f"Found {len(data['comments'])} comment(s)")
        for comment in data['comments']:
            print(f"   - {comment['user_name']}: {comment['comment'][:50]}...")
    else:
        print_test("Get comments", False, response.text)
    
    return passed

def test_confirm_receipt():
    """Test PUT /api/settlements/<id>/confirm"""
    print_section("TEST 6: Confirm Receipt")
    
    if not settlement_id:
        print_test("No settlement to confirm", False)
        return False
    
    confirm_data = {
        'notes': 'Amount received successfully'
    }
    
    response = requests.put(
        f"{BASE_URL}/settlements/{settlement_id}/confirm",
        json=confirm_data,
        headers=get_headers(receiver_token)
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Confirm receipt", True, f"New status: {data['settlement']['status']}")
        print(f"   Confirmed at: {data['settlement']['confirmed_at']}")
        print(f"   Completed at: {data['settlement']['completed_at']}")
    else:
        print_test("Confirm receipt", False, response.text)
    
    return passed

def test_get_history():
    """Test GET /api/settlements/history"""
    print_section("TEST 7: Get Settlement History")
    
    # Test without filters
    response = requests.get(
        f"{BASE_URL}/settlements/history",
        params={'household_id': household_id},
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Get history (no filters)", True,
                  f"Found {data['pagination']['total']} settlement(s)")
        print(f"   Pending: {data['summary']['pending_count']}")
        print(f"   Completed: {data['summary']['completed_count']}")
        print(f"   Total settled: R₣{data['summary']['total_settled']}")
    else:
        print_test("Get history (no filters)", False, response.text)
    
    # Test with status filter
    response = requests.get(
        f"{BASE_URL}/settlements/history",
        params={
            'household_id': household_id,
            'status': 'completed'
        },
        headers=get_headers()
    )
    
    if response.status_code == 200:
        data = response.json()
        print_test("Get history (status filter)", True,
                  f"Found {len(data['settlements'])} completed settlement(s)")
    else:
        print_test("Get history (status filter)", False, response.text)
    
    return passed

def test_cancel_settlement():
    """Test PUT /api/settlements/<id>/cancel"""
    print_section("TEST 8: Cancel Settlement")
    
    # Create a new settlement to cancel
    response = requests.get(
        f"{BASE_URL}/households/{household_id}/members",
        headers=get_headers()
    )
    
    if response.status_code != 200:
        print_test("Failed to get members for cancel test", False)
        return False
    
    members = response.json()['members']
    if len(members) < 2:
        print_test("Need at least 2 members", False)
        return False
    
    # Create settlement to cancel
    settlement_data = {
        'household_id': household_id,
        'from_user': members[0]['user_id'],
        'to_user': members[1]['user_id'],
        'amount': '25.00',
        'period_start': date.today().isoformat(),
        'period_end': date.today().isoformat()
    }
    
    response = requests.post(
        f"{BASE_URL}/settlements/",
        json=settlement_data,
        headers=get_headers()
    )
    
    if response.status_code != 201:
        print_test("Failed to create settlement for cancel test", False)
        return False
    
    cancel_settlement_id = response.json()['settlement']['id']
    
    # Now cancel it
    cancel_data = {
        'reason': 'Testing cancellation workflow'
    }
    
    response = requests.put(
        f"{BASE_URL}/settlements/{cancel_settlement_id}/cancel",
        json=cancel_data,
        headers=get_headers()
    )
    
    passed = response.status_code == 200
    if passed:
        data = response.json()
        print_test("Cancel settlement", True, f"New status: {data['settlement']['status']}")
        print(f"   Cancelled at: {data['settlement']['cancelled_at']}")
        print(f"   Reason: {data['settlement']['cancellation_reason']}")
    else:
        print_test("Cancel settlement", False, response.text)
    
    return passed

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  SETTLEMENT WORKFLOW API TEST SUITE")
    print("="*60)
    
    # Authenticate
    if not get_payer_token():
        print("\n❌ Authentication failed. Cannot continue.")
        return
    
    if not get_household():
        print("\n❌ No household found. Cannot continue.")
        return
    
    # Run tests
    results = []
    
    results.append(("Get Balances", test_get_balances()))
    results.append(("Create Settlement", test_create_settlement()))
    results.append(("Mark as Paid", test_mark_paid()))
    results.append(("Add Comment", test_add_comment()))
    results.append(("Get Comments", test_get_comments()))
    results.append(("Get Receiver Token", get_receiver_token()))
    results.append(("Confirm Receipt", test_confirm_receipt()))
    results.append(("Get History", test_get_history()))
    results.append(("Cancel Settlement", test_cancel_settlement()))
    
    # Summary
    print_section("TEST SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓" if result else "✗"
        print(f"{status} {test_name}")
    
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed}/{total} tests passed")
    if passed == total:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
    print('='*60)

if __name__ == '__main__':
    main()
