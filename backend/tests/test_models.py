import pytest
from app.models import User
from app import db

class TestUserModel:
    """Test User model"""
    
    def test_create_user(self, app):
        """Test creating a user"""
        with app.app_context():
            user = User(
                id='test-id',
                email='model@example.com',
                name='Model Test'
            )
            user.set_password('password123')
            
            db.session.add(user)
            db.session.commit()
            
            retrieved_user = User.query.filter_by(email='model@example.com').first()
            assert retrieved_user is not None
            assert retrieved_user.name == 'Model Test'
    
    def test_password_hashing(self, app):
        """Test password hashing"""
        with app.app_context():
            user = User(
                id='test-id-2',
                email='hash@example.com',
                name='Hash Test'
            )
            user.set_password('mypassword')
            
            # Password should be hashed
            assert user.password_hash != 'mypassword'
            
            # Should verify correct password
            assert user.check_password('mypassword') is True
            
            # Should reject incorrect password
            assert user.check_password('wrongpassword') is False
    
    def test_unique_email(self, app):
        """Test that email must be unique"""
        with app.app_context():
            user1 = User(
                id='user-1',
                email='unique@example.com',
                name='User One'
            )
            user1.set_password('password')
            db.session.add(user1)
            db.session.commit()
            
            user2 = User(
                id='user-2',
                email='unique@example.com',
                name='User Two'
            )
            user2.set_password('password')
            db.session.add(user2)
            
            with pytest.raises(Exception):  # Should raise IntegrityError
                db.session.commit()
