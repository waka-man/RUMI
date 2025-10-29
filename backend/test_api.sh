#!/bin/bash

# RUMI API Testing Script
# This script tests the main endpoints of the RUMI backend API

BASE_URL="http://localhost:5000"
echo "Testing RUMI API at $BASE_URL"
echo "================================"

# Test 1: Health Check
echo -e "\n1. Testing Health Check..."
curl -s "$BASE_URL/health" | jq .

# Test 2: Register User 1 (John)
echo -e "\n2. Registering User 1 (John) or Login if exists..."
RESPONSE1=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123",
    "name": "John Doe"
  }')

# Check if registration failed due to duplicate, then login
if echo "$RESPONSE1" | jq -e '.error' > /dev/null; then
  echo "User exists, logging in instead..."
  RESPONSE1=$(curl -s -X POST "$BASE_URL/api/auth/login" \
    -H "Content-Type: application/json" \
    -d '{
      "email": "john@example.com",
      "password": "password123"
    }')
fi

echo "$RESPONSE1" | jq .
USER1_TOKEN=$(echo "$RESPONSE1" | jq -r '.access_token')
USER1_ID=$(echo "$RESPONSE1" | jq -r '.user.id')

# Test 3: Register User 2 (Jane)
echo -e "\n3. Registering User 2 (Jane) or Login if exists..."
RESPONSE2=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane@example.com",
    "password": "password123",
    "name": "Jane Smith"
  }')

# Check if registration failed due to duplicate, then login
if echo "$RESPONSE2" | jq -e '.error' > /dev/null; then
  echo "User exists, logging in instead..."
  RESPONSE2=$(curl -s -X POST "$BASE_URL/api/auth/login" \
    -H "Content-Type: application/json" \
    -d '{
      "email": "jane@example.com",
      "password": "password123"
    }')
fi

echo "$RESPONSE2" | jq .
USER2_TOKEN=$(echo "$RESPONSE2" | jq -r '.access_token')
USER2_ID=$(echo "$RESPONSE2" | jq -r '.user.id')

# Test 4: Login
echo -e "\n4. Testing Login with John's credentials..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }')
echo "$LOGIN_RESPONSE" | jq .

# Test 5: Get Current User
echo -e "\n5. Getting Current User Info (John)..."
curl -s -X GET "$BASE_URL/api/auth/me" \
  -H "Authorization: Bearer $USER1_TOKEN" | jq .

# Test 6: Test Invalid Login
echo -e "\n6. Testing Invalid Login..."
curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "wrongpassword"
  }' | jq .

# Test 7: Test Duplicate Registration
echo -e "\n7. Testing Duplicate Registration..."
curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123",
    "name": "John Duplicate"
  }' | jq .

echo -e "\n================================"
echo "Test completed!"
echo "User 1 ID: $USER1_ID"
echo "User 2 ID: $USER2_ID"
echo "User 1 Token: $USER1_TOKEN"
echo "User 2 Token: $USER2_TOKEN"
