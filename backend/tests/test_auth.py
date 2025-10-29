import pytest

class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_register_success(self, client):
        """Test successful user registration"""
        response = client.post('/api/auth/register', json={
            'email': 'newuser@example.com',
            'password': 'password123',
            'name': 'New User'
        })
        
        assert response.status_code == 201
        assert 'access_token' in response.json
        assert 'refresh_token' in response.json
        assert response.json['user']['email'] == 'newuser@example.com'
        assert response.json['user']['name'] == 'New User'
    
    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email"""
        # Register first user
        client.post('/api/auth/register', json={
            'email': 'duplicate@example.com',
            'password': 'password123',
            'name': 'First User'
        })
        
        # Try to register with same email
        response = client.post('/api/auth/register', json={
            'email': 'duplicate@example.com',
            'password': 'password123',
            'name': 'Second User'
        })
        
        assert response.status_code == 400
        assert 'already registered' in response.json['error'].lower()
    
    def test_register_invalid_email(self, client):
        """Test registration with invalid email"""
        response = client.post('/api/auth/register', json={
            'email': 'invalid-email',
            'password': 'password123',
            'name': 'Test User'
        })
        
        assert response.status_code == 400
    
    def test_register_short_password(self, client):
        """Test registration with short password"""
        response = client.post('/api/auth/register', json={
            'email': 'test@example.com',
            'password': '12345',  # Less than 6 characters
            'name': 'Test User'
        })
        
        assert response.status_code == 400
    
    def test_login_success(self, client):
        """Test successful login"""
        # Register user
        client.post('/api/auth/register', json={
            'email': 'login@example.com',
            'password': 'password123',
            'name': 'Login User'
        })
        
        # Login
        response = client.post('/api/auth/login', json={
            'email': 'login@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        assert 'access_token' in response.json
        assert 'refresh_token' in response.json
        assert response.json['user']['email'] == 'login@example.com'
    
    def test_login_wrong_password(self, client):
        """Test login with wrong password"""
        # Register user
        client.post('/api/auth/register', json={
            'email': 'user@example.com',
            'password': 'password123',
            'name': 'Test User'
        })
        
        # Try to login with wrong password
        response = client.post('/api/auth/login', json={
            'email': 'user@example.com',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        assert 'invalid credentials' in response.json['error'].lower()
    
    def test_login_nonexistent_user(self, client):
        """Test login with non-existent user"""
        response = client.post('/api/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 401
    
    def test_get_current_user(self, client, auth_headers):
        """Test getting current user profile"""
        response = client.get('/api/auth/me', headers=auth_headers)
        
        assert response.status_code == 200
        assert 'user' in response.json
        assert response.json['user']['email'] == 'test@example.com'
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token"""
        response = client.get('/api/auth/me')
        
        assert response.status_code == 401
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token"""
        headers = {'Authorization': 'Bearer invalid_token'}
        response = client.get('/api/auth/me', headers=headers)
        
        assert response.status_code == 422
    
    def test_refresh_token(self, client):
        """Test refreshing access token"""
        # Register user
        register_response = client.post('/api/auth/register', json={
            'email': 'refresh@example.com',
            'password': 'password123',
            'name': 'Refresh User'
        })
        
        refresh_token = register_response.json['refresh_token']
        headers = {'Authorization': f'Bearer {refresh_token}'}
        
        # Refresh token
        response = client.post('/api/auth/refresh', headers=headers)
        
        assert response.status_code == 200
        assert 'access_token' in response.json
