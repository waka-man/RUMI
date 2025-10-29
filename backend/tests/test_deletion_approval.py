import pytest
import json
from app.models import User, Household, HouseholdMember, Expense, ExpenseApproval, DeletionApproval
from app import db
import uuid
from datetime import date

class TestDeletionApproval:
    """Test expense deletion approval workflow"""
    
    @pytest.fixture
    def setup_household_with_expense(self, app, auth_headers):
        """Create a household with members and an approved expense"""
        with app.app_context():
            # Create users
            user1 = User(
                id=str(uuid.uuid4()),
                email='deleter@example.com',
                name='Deleter User'
            )
            user1.set_password('password123')
            
            user2 = User(
                id=str(uuid.uuid4()),
                email='approver@example.com',
                name='Approver User'
            )
            user2.set_password('password123')
            
            db.session.add(user1)
            db.session.add(user2)
            db.session.commit()
            
            # Create household
            household = Household(
                id=str(uuid.uuid4()),
                name='Test Household',
                created_by=user1.id,
                invite_code='TEST123'
            )
            db.session.add(household)
            
            # Add members
            member1 = HouseholdMember(
                id=str(uuid.uuid4()),
                household_id=household.id,
                user_id=user1.id,
                role='admin'
            )
            member2 = HouseholdMember(
                id=str(uuid.uuid4()),
                household_id=household.id,
                user_id=user2.id,
                role='member'
            )
            db.session.add(member1)
            db.session.add(member2)
            
            # Create an approved expense
            expense = Expense(
                id=str(uuid.uuid4()),
                household_id=household.id,
                paid_by=user1.id,
                amount=100.00,
                expense_name='Test Expense',
                description='For deletion test',
                date=date.today(),
                status='approved'
            )
            db.session.add(expense)
            
            # Add approvals
            approval1 = ExpenseApproval(
                id=str(uuid.uuid4()),
                expense_id=expense.id,
                user_id=user1.id,
                status='approved'
            )
            approval2 = ExpenseApproval(
                id=str(uuid.uuid4()),
                expense_id=expense.id,
                user_id=user2.id,
                status='approved'
            )
            db.session.add(approval1)
            db.session.add(approval2)
            db.session.commit()
            
            # Extract IDs before leaving context to avoid DetachedInstanceError
            return {
                'user1_id': user1.id,
                'user2_id': user2.id,
                'household_id': household.id,
                'expense_id': expense.id
            }
    
    def test_request_deletion(self, client, app, setup_household_with_expense):
        """Test requesting deletion of an expense"""
        data = setup_household_with_expense
        user1_id = data['user1_id']
        expense_id = data['expense_id']
        
        # Login as user1
        login_response = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token = login_response.json['access_token']
        
        # Request deletion
        response = client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        assert 'Deletion request created' in response.json['message']
        
        # Check expense status changed to pending_deletion
        with app.app_context():
            expense = Expense.query.get(expense_id)
            assert expense.status == 'pending_deletion'
            assert expense.deletion_requested_by == user1_id
            assert expense.deletion_requested_at is not None
            
            # Check deletion approval records created
            deletion_approvals = DeletionApproval.query.filter_by(expense_id=expense_id).all()
            assert len(deletion_approvals) == 2
            
            # Requester should be auto-approved
            requester_approval = next(da for da in deletion_approvals if da.user_id == user1_id)
            assert requester_approval.status == 'approved'
            
            # Other member should be pending
            other_approval = next(da for da in deletion_approvals if da.user_id != user1_id)
            assert other_approval.status == 'pending'
    
    def test_cannot_request_deletion_twice(self, client, app, setup_household_with_expense):
        """Test that deletion cannot be requested twice"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token = login_response.json['access_token']
        
        # Request deletion once
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        # Try to request deletion again
        response = client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 400
        assert 'already requested' in response.json['error']
    
    def test_approve_deletion(self, client, app, setup_household_with_expense):
        """Test approving a deletion request"""
        data = setup_household_with_expense
        user2_id = data['user2_id']
        expense_id = data['expense_id']
        
        # User1 requests deletion
        login1 = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token1 = login1.json['access_token']
        
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token1}'}
        )
        
        # User2 approves deletion
        login2 = client.post('/api/auth/login', json={
            'email': 'approver@example.com',
            'password': 'password123'
        })
        token2 = login2.json['access_token']
        
        response = client.post(
            f'/api/expenses/{expense_id}/approve-deletion',
            headers={'Authorization': f'Bearer {token2}'},
            json={'status': 'approved'}
        )
        
        assert response.status_code == 200
        assert response.json['deleted'] is True
        
        # Check expense is actually deleted
        with app.app_context():
            expense = Expense.query.get(expense_id)
            assert expense is None
            
            # Check deletion approvals are cleaned up
            deletion_approvals = DeletionApproval.query.filter_by(expense_id=expense_id).all()
            assert len(deletion_approvals) == 0
    
    def test_reject_deletion(self, client, app, setup_household_with_expense):
        """Test rejecting a deletion request"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # User1 requests deletion
        login1 = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token1 = login1.json['access_token']
        
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token1}'}
        )
        
        # User2 rejects deletion
        login2 = client.post('/api/auth/login', json={
            'email': 'approver@example.com',
            'password': 'password123'
        })
        token2 = login2.json['access_token']
        
        response = client.post(
            f'/api/expenses/{expense_id}/approve-deletion',
            headers={'Authorization': f'Bearer {token2}'},
            json={'status': 'rejected'}
        )
        
        assert response.status_code == 200
        assert 'deleted' not in response.json or response.json['deleted'] is False
        
        # Check expense is NOT deleted and status restored
        with app.app_context():
            expense = Expense.query.get(expense_id)
            assert expense is not None
            assert expense.status == 'approved'  # Restored to original status
            assert expense.deletion_requested_by is None
            assert expense.deletion_requested_at is None
            
            # Check deletion approvals are cleaned up
            deletion_approvals = DeletionApproval.query.filter_by(expense_id=expense_id).all()
            assert len(deletion_approvals) == 0
    
    def test_cancel_deletion(self, client, app, setup_household_with_expense):
        """Test requester cancelling their deletion request"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # Login as requester
        login_response = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token = login_response.json['access_token']
        
        # Request deletion
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        # Cancel deletion
        response = client.post(
            f'/api/expenses/{expense_id}/cancel-deletion',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        assert 'cancelled' in response.json['message']
        
        # Check expense status restored
        with app.app_context():
            expense = Expense.query.get(expense_id)
            assert expense.status == 'approved'
            assert expense.deletion_requested_by is None
            assert expense.deletion_requested_at is None
            
            # Check deletion approvals cleaned up
            deletion_approvals = DeletionApproval.query.filter_by(expense_id=expense_id).all()
            assert len(deletion_approvals) == 0
    
    def test_only_requester_can_cancel(self, client, app, setup_household_with_expense):
        """Test that only the requester can cancel deletion"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # User1 requests deletion
        login1 = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token1 = login1.json['access_token']
        
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token1}'}
        )
        
        # User2 tries to cancel (should fail)
        login2 = client.post('/api/auth/login', json={
            'email': 'approver@example.com',
            'password': 'password123'
        })
        token2 = login2.json['access_token']
        
        response = client.post(
            f'/api/expenses/{expense_id}/cancel-deletion',
            headers={'Authorization': f'Bearer {token2}'}
        )
        
        assert response.status_code == 403
        assert 'Only the requester can cancel' in response.json['error']
    
    def test_deletion_includes_in_expense_list(self, client, app, setup_household_with_expense):
        """Test that expenses with pending_deletion status are included in expense list"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # Login and request deletion
        login_response = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token = login_response.json['access_token']
        
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        # Get expenses list
        response = client.get(
            '/api/expenses/',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        expenses = response.json['expenses']
        
        # Find our expense
        our_expense = next(e for e in expenses if e['id'] == expense_id)
        assert our_expense['status'] == 'pending_deletion'
        assert 'deletion_approvals' in our_expense
        assert len(our_expense['deletion_approvals']) == 2
    
    def test_deletion_approval_with_user_names(self, client, app, setup_household_with_expense):
        """Test that deletion approvals include user names"""
        data = setup_household_with_expense
        expense_id = data['expense_id']
        
        # Login and request deletion
        login_response = client.post('/api/auth/login', json={
            'email': 'deleter@example.com',
            'password': 'password123'
        })
        token = login_response.json['access_token']
        
        client.delete(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        # Get expense details
        response = client.get(
            f'/api/expenses/{expense_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        expense_data = response.json['expense']
        
        # Check deletion approvals have user names
        deletion_approvals = expense_data['deletion_approvals']
        assert all('user_name' in da for da in deletion_approvals)
        assert any(da['user_name'] == 'Deleter User' for da in deletion_approvals)
        assert any(da['user_name'] == 'Approver User' for da in deletion_approvals)
