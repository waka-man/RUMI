import pytest
from app import create_app, db
from app.models import User, Household, HouseholdMember, Expense
import uuid

@pytest.fixture
def app():
    """Create and configure a test app instance"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Register a user and return auth headers"""
    response = client.post('/api/auth/register', json={
        'email': 'test@example.com',
        'password': 'password123',
        'name': 'Test User'
    })
    token = response.json['access_token']
    return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def two_users(client):
    """Create two users and return their tokens and IDs"""
    # User 1
    response1 = client.post('/api/auth/register', json={
        'email': 'user1@example.com',
        'password': 'password123',
        'name': 'User One'
    })
    user1_data = response1.json
    
    # User 2
    response2 = client.post('/api/auth/register', json={
        'email': 'user2@example.com',
        'password': 'password123',
        'name': 'User Two'
    })
    user2_data = response2.json
    
    return {
        'user1': {
            'id': user1_data['user']['id'],
            'token': user1_data['access_token'],
            'email': user1_data['user']['email'],
            'headers': {'Authorization': f"Bearer {user1_data['access_token']}"}
        },
        'user2': {
            'id': user2_data['user']['id'],
            'token': user2_data['access_token'],
            'email': user2_data['user']['email'],
            'headers': {'Authorization': f"Bearer {user2_data['access_token']}"}
        }
    }
