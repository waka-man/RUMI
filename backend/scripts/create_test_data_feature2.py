#!/usr/bin/env python3
"""
Create test data for Feature 2 testing
Creates a household and several expenses with various categories, amounts, and dates
"""

import requests
import json
from datetime import datetime, timedelta
import random

BASE_URL = "http://localhost:5000/api"
TEST_EMAIL = "testprofile@rumi.com"
TEST_PASSWORD = "NewPassword456!"

def login(email, password):
    """Login and get token"""
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": email, "password": password}
    )
    if response.status_code == 200:
        return response.json()['access_token']
    return None

def create_household(token, name):
    """Create a household"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/households/",
        headers=headers,
        json={"name": name}
    )
    if response.status_code == 201:
        return response.json()['household']['id']
    return None

def create_expense(token, household_id, paid_by, expense_data):
    """Create an expense"""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "household_id": household_id,
        "paid_by": paid_by,
        **expense_data
    }
    response = requests.post(
        f"{BASE_URL}/expenses/",
        headers=headers,
        json=data
    )
    return response.status_code == 201

def main():
    print("\n" + "="*60)
    print("Creating Test Data for Feature 2")
    print("="*60)
    
    # Login
    # email = input("\nEnter email: ").strip() or "testprofile@rumi.com"
    # password = input("Enter password: ").strip() or "TestPassword123!"
    email = TEST_EMAIL
    password = TEST_PASSWORD
    
    print("\nLogging in...")
    token = login(email, password)
    if not token:
        print("❌ Login failed")
        return
    print("✅ Logged in successfully")
    
    # Get user ID
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/auth/profile", headers=headers)
    if response.status_code != 200:
        print("❌ Failed to get user profile")
        return
    user_id = response.json()['user']['id']
    print(f"✅ User ID: {user_id}")
    
    # Create household
    print("\nCreating household...")
    household_id = create_household(token, "Test Feature 2 Household")
    if not household_id:
        # Try to get existing household
        response = requests.get(f"{BASE_URL}/households/", headers=headers)
        if response.status_code == 200 and response.json()['households']:
            household_id = response.json()['households'][0]['id']
            print(f"✅ Using existing household: {household_id}")
        else:
            print("❌ Failed to create/get household")
            return
    else:
        print(f"✅ Created household: {household_id}")
    
    # Sample expenses
    categories = ["groceries", "utilities", "rent", "entertainment", "transportation", "dining", "healthcare", "shopping"]
    expense_names = {
        "groceries": ["Whole Foods", "Trader Joe's", "Safeway", "Farmers Market", "Costco"],
        "utilities": ["Electric Bill", "Water Bill", "Gas Bill", "Internet", "Phone Bill"],
        "rent": ["Monthly Rent", "Rent Payment"],
        "entertainment": ["Netflix", "Movie Tickets", "Concert", "Spotify", "Game Purchase"],
        "transportation": ["Gas", "Uber", "Bus Pass", "Car Insurance", "Parking"],
        "dining": ["Restaurant", "Coffee Shop", "Pizza Delivery", "Lunch", "Dinner Out"],
        "healthcare": ["Pharmacy", "Doctor Visit", "Dental Checkup", "Gym Membership"],
        "shopping": ["Amazon", "Target", "Clothing", "Electronics", "Furniture"]
    }
    
    print("\nCreating test expenses...")
    created = 0
    today = datetime.now().date()
    
    # Create 30 expenses over the last 60 days
    for i in range(30):
        category = random.choice(categories)
        expense_name = random.choice(expense_names[category])
        amount = round(random.uniform(10, 500), 2)
        date = (today - timedelta(days=random.randint(0, 60))).isoformat()
        
        expense_data = {
            "expense_name": expense_name,
            "amount": amount,
            "category": category,
            "date": date,
            "description": f"Test expense for {expense_name}"
        }
        
        if create_expense(token, household_id, user_id, expense_data):
            created += 1
            if created % 5 == 0:
                print(f"  Created {created} expenses...")
    
    print(f"\n✅ Created {created} test expenses!")
    print("\n" + "="*60)
    print("Test data creation complete!")
    print("You can now run: python scripts/test_feature2_endpoints.py")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
