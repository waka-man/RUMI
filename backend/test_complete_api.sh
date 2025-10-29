#!/bin/bash

# Complete API Test Script for RUMI
# Tests the full workflow: Auth → Households → Expenses → Settlements

BASE_URL="http://localhost:5000"
echo "=========================================="
echo "RUMI Complete API Test"
echo "=========================================="

# Clean up function
cleanup() {
    echo -e "\n\nTest completed with exit code: $?"
}
trap cleanup EXIT

# Test 1: Register two users
echo -e "\n1. Registering User 1 (John)..."
USER1=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john_test@example.com",
    "password": "password123",
    "name": "John Doe"
  }')

if echo "$USER1" | jq -e '.error' > /dev/null; then
    echo "User already exists, logging in..."
    USER1=$(curl -s -X POST "$BASE_URL/api/auth/login" \
      -H "Content-Type: application/json" \
      -d '{
        "email": "john_test@example.com",
        "password": "password123"
      }')
fi

USER1_TOKEN=$(echo "$USER1" | jq -r '.access_token')
USER1_ID=$(echo "$USER1" | jq -r '.user.id')
echo "User 1 ID: $USER1_ID"

echo -e "\n2. Registering User 2 (Jane)..."
USER2=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane_test@example.com",
    "password": "password123",
    "name": "Jane Smith"
  }')

if echo "$USER2" | jq -e '.error' > /dev/null; then
    echo "User already exists, logging in..."
    USER2=$(curl -s -X POST "$BASE_URL/api/auth/login" \
      -H "Content-Type: application/json" \
      -d '{
        "email": "jane_test@example.com",
        "password": "password123"
      }')
fi

USER2_TOKEN=$(echo "$USER2" | jq -r '.access_token')
USER2_ID=$(echo "$USER2" | jq -r '.user.id')
echo "User 2 ID: $USER2_ID"

# Test 2: Create a household
echo -e "\n3. Creating Household..."
HOUSEHOLD=$(curl -s -X POST "$BASE_URL/api/households/" \
  -H "Authorization: Bearer $USER1_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Apartment"
  }')
echo "$HOUSEHOLD" | jq .

HOUSEHOLD_ID=$(echo "$HOUSEHOLD" | jq -r '.household.id')
INVITE_CODE=$(echo "$HOUSEHOLD" | jq -r '.household.invite_code')
echo "Household ID: $HOUSEHOLD_ID"
echo "Invite Code: $INVITE_CODE"

# Test 3: User 2 joins household
echo -e "\n4. User 2 Joining Household..."
JOIN=$(curl -s -X POST "$BASE_URL/api/households/join" \
  -H "Authorization: Bearer $USER2_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"invite_code\": \"$INVITE_CODE\"
  }")
echo "$JOIN" | jq .

# Test 4: Get household members
echo -e "\n5. Getting Household Members..."
MEMBERS=$(curl -s -X GET "$BASE_URL/api/households/$HOUSEHOLD_ID/members" \
  -H "Authorization: Bearer $USER1_TOKEN")
echo "$MEMBERS" | jq .

# Test 5: Create expenses
echo -e "\n6. Creating Expense 1 (Groceries - John paid)..."
EXPENSE1=$(curl -s -X POST "$BASE_URL/api/expenses/" \
  -H "Authorization: Bearer $USER1_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"household_id\": \"$HOUSEHOLD_ID\",
    \"paid_by\": \"$USER1_ID\",
    \"amount\": \"100.00\",
    \"expense_name\": \"Groceries\",
    \"description\": \"Weekly grocery shopping\",
    \"category\": \"Food\",
    \"date\": \"$(date +%Y-%m-%d)\"
  }")
echo "$EXPENSE1" | jq .

EXPENSE1_ID=$(echo "$EXPENSE1" | jq -r '.expense.id')

echo -e "\n7. Creating Expense 2 (Utilities - Jane paid)..."
EXPENSE2=$(curl -s -X POST "$BASE_URL/api/expenses/" \
  -H "Authorization: Bearer $USER2_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"household_id\": \"$HOUSEHOLD_ID\",
    \"paid_by\": \"$USER2_ID\",
    \"amount\": \"60.00\",
    \"expense_name\": \"Electricity Bill\",
    \"description\": \"Monthly electricity\",
    \"category\": \"Utilities\",
    \"date\": \"$(date +%Y-%m-%d)\"
  }")
echo "$EXPENSE2" | jq .

EXPENSE2_ID=$(echo "$EXPENSE2" | jq -r '.expense.id')

# Test 6: Approve expenses
echo -e "\n8. User 2 Approving Expense 1..."
APPROVE1=$(curl -s -X POST "$BASE_URL/api/expenses/$EXPENSE1_ID/approve" \
  -H "Authorization: Bearer $USER2_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved"
  }')
echo "$APPROVE1" | jq .

echo -e "\n9. User 1 Approving Expense 2..."
APPROVE2=$(curl -s -X POST "$BASE_URL/api/expenses/$EXPENSE2_ID/approve" \
  -H "Authorization: Bearer $USER1_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved"
  }')
echo "$APPROVE2" | jq .

# Test 7: Get expenses
echo -e "\n10. Getting All Expenses..."
EXPENSES=$(curl -s -X GET "$BASE_URL/api/expenses/?household_id=$HOUSEHOLD_ID" \
  -H "Authorization: Bearer $USER1_TOKEN")
echo "$EXPENSES" | jq .

# Test 8: Get line items (autocomplete)
echo -e "\n11. Getting Line Items..."
LINE_ITEMS=$(curl -s -X GET "$BASE_URL/api/expenses/line-items/$HOUSEHOLD_ID" \
  -H "Authorization: Bearer $USER1_TOKEN")
echo "$LINE_ITEMS" | jq .

# Test 9: Calculate balances
echo -e "\n12. Calculating Balances..."
BALANCES=$(curl -s -X GET "$BASE_URL/api/settlements/balances?household_id=$HOUSEHOLD_ID" \
  -H "Authorization: Bearer $USER1_TOKEN")
echo "$BALANCES" | jq .

echo -e "\n=========================================="
echo "Test Summary:"
echo "- Created 2 users"
echo "- Created 1 household"  
echo "- User 2 joined household"
echo "- Created 2 expenses"
echo "- Both expenses approved"
echo "- Calculated balances"
echo "=========================================="
