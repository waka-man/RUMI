#!/usr/bin/env python3
"""
Test script for Feature 2: Enhanced Expense Discovery
Tests all new search, filter, sort, pagination, and statistics endpoints
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000/api"

# Test credentials - you can override these with environment variables
import os
import sys

# TEST_EMAIL = os.getenv("TEST_EMAIL")
# TEST_PASSWORD = os.getenv("TEST_PASSWORD")

TEST_EMAIL = "testprofile@rumi.com"
TEST_PASSWORD = "NewPassword456!"

# If not set via env, prompt user
if not TEST_EMAIL or not TEST_PASSWORD:
    print("\n" + "="*60)
    print("  Test Credentials Required")
    print("="*60)
    print("You can set TEST_EMAIL and TEST_PASSWORD env variables,")
    print("or enter them now:\n")
    
    if not TEST_EMAIL:
        TEST_EMAIL = input("Email: ").strip()
    if not TEST_PASSWORD:
        import getpass
        TEST_PASSWORD = getpass.getpass("Password: ").strip()
    
    if not TEST_EMAIL or not TEST_PASSWORD:
        print("❌ Email and password are required!")
        sys.exit(1)

def print_section(title):
    """Print a section header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_result(test_name, success, response=None):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {test_name}")
    if response and not success:
        print(f"  Error: {response.get('error', 'Unknown error')}")

def login():
    """Login and get JWT token"""
    print_section("Authentication")
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
    )
    
    if response.status_code == 200:
        token = response.json().get('access_token')
        print_result("Login successful", True)
        return token
    else:
        print_result("Login failed", False, response.json())
        print("\n💡 Tip: Make sure you have a valid user account.")
        print("   You can create one by:")
        print("   1. Running the frontend and registering")
        print("   2. Using the /api/auth/register endpoint")
        return None

def test_basic_expenses(token):
    """Test basic expense retrieval (no filters)"""
    print_section("Test 1: Basic Expense Retrieval")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/expenses/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print_result("Get all expenses", True)
        print(f"  Total expenses: {data['pagination']['total']}")
        print(f"  Page: {data['pagination']['page']} of {data['pagination']['pages']}")
        print(f"  Per page: {data['pagination']['per_page']}")
        return True
    else:
        print_result("Get all expenses", False, response.json())
        return False

def test_search(token):
    """Test search functionality"""
    print_section("Test 2: Search Functionality")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test search by expense name
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"search": "grocery"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result(f"Search for 'grocery'", True)
        print(f"  Found: {data['pagination']['total']} expenses")
        if data['expenses']:
            print(f"  First result: {data['expenses'][0]['expense_name']}")
    else:
        print_result("Search", False, response.json())

def test_sorting(token):
    """Test sorting functionality"""
    print_section("Test 3: Sorting")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test sort by amount (descending)
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"sort_by": "amount", "sort_order": "desc", "per_page": 5}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Sort by amount (desc)", True)
        if data['expenses']:
            print("  Top 5 expenses by amount:")
            for expense in data['expenses'][:5]:
                print(f"    ${expense['amount']} - {expense['expense_name']}")
    else:
        print_result("Sort by amount", False, response.json())
    
    # Test sort by date (ascending)
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"sort_by": "date", "sort_order": "asc", "per_page": 3}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Sort by date (asc)", True)
        if data['expenses']:
            print("  Oldest 3 expenses:")
            for expense in data['expenses']:
                print(f"    {expense['date']} - {expense['expense_name']}")
    else:
        print_result("Sort by date", False, response.json())

def test_filtering(token):
    """Test filtering functionality"""
    print_section("Test 4: Filtering")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test category filter
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"category": "groceries"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Filter by category", True)
        print(f"  Found: {data['pagination']['total']} grocery expenses")
    else:
        print_result("Filter by category", False, response.json())
    
    # Test amount range filter
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"min_amount": 50, "max_amount": 150}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Filter by amount range ($50-$150)", True)
        print(f"  Found: {data['pagination']['total']} expenses in range")
    else:
        print_result("Filter by amount range", False, response.json())

def test_pagination(token):
    """Test pagination"""
    print_section("Test 5: Pagination")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test page 1
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"page": 1, "per_page": 5}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Page 1 (5 per page)", True)
        print(f"  Total: {data['pagination']['total']}")
        print(f"  Pages: {data['pagination']['pages']}")
        print(f"  Has next: {data['pagination']['has_next']}")
        print(f"  Has prev: {data['pagination']['has_prev']}")
    else:
        print_result("Pagination page 1", False, response.json())
    
    # Test page 2
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={"page": 2, "per_page": 5}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Page 2 (5 per page)", True)
        print(f"  Has next: {data['pagination']['has_next']}")
        print(f"  Has prev: {data['pagination']['has_prev']}")
    else:
        print_result("Pagination page 2", False, response.json())

def test_dashboard_recent(token):
    """Test dashboard recent expenses endpoint"""
    print_section("Test 6: Dashboard Recent Expenses")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/expenses/dashboard-recent", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print_result("Get dashboard recent expenses", True)
        print(f"  Retrieved: {len(data['expenses'])} expenses (max 10)")
        if data['expenses']:
            print("  Most recent expenses:")
            for expense in data['expenses'][:3]:
                print(f"    {expense['date']} - ${expense['amount']} - {expense['expense_name']}")
    else:
        print_result("Dashboard recent expenses", False, response.json())

def test_categories(token):
    """Test categories endpoint"""
    print_section("Test 7: Categories Endpoint")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # First get a household ID
    response = requests.get(f"{BASE_URL}/households/", headers=headers)
    if response.status_code != 200 or not response.json().get('households'):
        print_result("Get categories - no households", False)
        return
    
    household_id = response.json()['households'][0]['id']
    
    # Now get categories
    response = requests.get(
        f"{BASE_URL}/expenses/categories",
        headers=headers,
        params={"household_id": household_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Get categories", True)
        print(f"  Found: {len(data['categories'])} unique categories")
        if data['categories']:
            print("  Top categories:")
            for cat in data['categories'][:5]:
                print(f"    {cat['category']}: {cat['count']} expenses")
    else:
        print_result("Get categories", False, response.json())

def test_payers(token):
    """Test payers endpoint"""
    print_section("Test 8: Payers Endpoint")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # First get a household ID
    response = requests.get(f"{BASE_URL}/households/", headers=headers)
    if response.status_code != 200 or not response.json().get('households'):
        print_result("Get payers - no households", False)
        return
    
    household_id = response.json()['households'][0]['id']
    
    # Now get payers
    response = requests.get(
        f"{BASE_URL}/expenses/payers",
        headers=headers,
        params={"household_id": household_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Get payers", True)
        print(f"  Found: {len(data['payers'])} payers")
        if data['payers']:
            print("  Payers:")
            for payer in data['payers']:
                print(f"    {payer['name']}: {payer['expense_count']} expenses")
    else:
        print_result("Get payers", False, response.json())

def test_stats(token):
    """Test statistics endpoint"""
    print_section("Test 9: Statistics Endpoint")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # First get a household ID
    response = requests.get(f"{BASE_URL}/households/", headers=headers)
    if response.status_code != 200 or not response.json().get('households'):
        print_result("Get stats - no households", False)
        return
    
    household_id = response.json()['households'][0]['id']
    
    # Now get stats
    response = requests.get(
        f"{BASE_URL}/expenses/stats",
        headers=headers,
        params={"household_id": household_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Get statistics", True)
        print(f"  Total expenses: {data['total_expenses']}")
        print(f"  Total amount: ${data['total_amount']:.2f}")
        print(f"  Average amount: ${data['avg_amount']:.2f}")
        print(f"  Most common category: {data['most_common_category']}")
        print(f"  Date range: {data['date_range']['earliest']} to {data['date_range']['latest']}")
    else:
        print_result("Get statistics", False, response.json())

def test_combined_filters(token):
    """Test combined filters"""
    print_section("Test 10: Combined Filters")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Combine search + sort + pagination
    response = requests.get(
        f"{BASE_URL}/expenses/",
        headers=headers,
        params={
            "search": "e",  # Search for expenses with 'e'
            "sort_by": "amount",
            "sort_order": "desc",
            "page": 1,
            "per_page": 10
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print_result("Combined: search + sort + pagination", True)
        print(f"  Found: {data['pagination']['total']} matching expenses")
        print(f"  Showing page {data['pagination']['page']} of {data['pagination']['pages']}")
    else:
        print_result("Combined filters", False, response.json())

def main():
    """Run all tests"""
    print("\n" + "🚀 "*20)
    print("FEATURE 2: Enhanced Expense Discovery - Backend Tests")
    print("🚀 "*20)
    
    # Login
    token = login()
    if not token:
        print("\n❌ Failed to login. Cannot continue tests.")
        return
    
    # Run all tests
    test_basic_expenses(token)
    test_search(token)
    test_sorting(token)
    test_filtering(token)
    test_pagination(token)
    test_dashboard_recent(token)
    test_categories(token)
    test_payers(token)
    test_stats(token)
    test_combined_filters(token)
    
    print("\n" + "="*60)
    print(" ✅ All tests completed!")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
