import pytest
from app.utils.calculations import calculate_balances, calculate_settlements
from app.models import Expense, HouseholdMember
from decimal import Decimal

class TestCalculations:
    """Test calculation utilities"""
    
    def test_calculate_balances_simple(self):
        """Test balance calculation with simple expenses"""
        # Mock data
        class MockMember:
            def __init__(self, user_id):
                self.user_id = user_id
        
        class MockExpense:
            def __init__(self, paid_by, amount, status='approved'):
                self.paid_by = paid_by
                self.amount = Decimal(str(amount))
                self.status = status
        
        members = [MockMember('user1'), MockMember('user2')]
        expenses = [
            MockExpense('user1', 100, 'approved'),  # User1 paid $100
        ]
        
        balances = calculate_balances(expenses, members)
        
        # User1 should be owed $50 (paid $100, owes $50)
        assert balances['user1'] == 50.0
        # User2 should owe $50
        assert balances['user2'] == -50.0
    
    def test_calculate_balances_multiple_expenses(self):
        """Test balance calculation with multiple expenses"""
        class MockMember:
            def __init__(self, user_id):
                self.user_id = user_id
        
        class MockExpense:
            def __init__(self, paid_by, amount, status='approved'):
                self.paid_by = paid_by
                self.amount = Decimal(str(amount))
                self.status = status
        
        members = [MockMember('user1'), MockMember('user2')]
        expenses = [
            MockExpense('user1', 100, 'approved'),
            MockExpense('user2', 60, 'approved'),
        ]
        
        balances = calculate_balances(expenses, members)
        
        # User1: paid $100, owes $80 (half of $160) = $20 credit
        assert balances['user1'] == 20.0
        # User2: paid $60, owes $80 = $20 debt
        assert balances['user2'] == -20.0
    
    def test_calculate_balances_ignore_pending(self):
        """Test that pending expenses are ignored"""
        class MockMember:
            def __init__(self, user_id):
                self.user_id = user_id
        
        class MockExpense:
            def __init__(self, paid_by, amount, status='approved'):
                self.paid_by = paid_by
                self.amount = Decimal(str(amount))
                self.status = status
        
        members = [MockMember('user1'), MockMember('user2')]
        expenses = [
            MockExpense('user1', 100, 'approved'),
            MockExpense('user2', 200, 'pending'),  # Should be ignored
        ]
        
        balances = calculate_balances(expenses, members)
        
        # Only the approved expense should count
        assert balances['user1'] == 50.0
        assert balances['user2'] == -50.0
    
    def test_calculate_settlements_simple(self):
        """Test settlement calculation"""
        balances = {
            'user1': 50.0,   # User1 is owed $50
            'user2': -50.0,  # User2 owes $50
        }
        
        settlements = calculate_settlements(balances)
        
        assert len(settlements) == 1
        assert settlements[0]['from_user'] == 'user2'
        assert settlements[0]['to_user'] == 'user1'
        assert settlements[0]['amount'] == 50.0
    
    def test_calculate_settlements_multiple(self):
        """Test settlement calculation with multiple users"""
        balances = {
            'user1': 40.0,   # Owed $40
            'user2': -30.0,  # Owes $30
            'user3': -10.0,  # Owes $10
        }
        
        settlements = calculate_settlements(balances)
        
        # Should create optimal settlements
        total_settlements = sum(s['amount'] for s in settlements)
        assert total_settlements == 40.0
        
        # Verify all debts are from debtors
        for settlement in settlements:
            assert balances[settlement['from_user']] < 0
            assert balances[settlement['to_user']] > 0
    
    def test_calculate_settlements_balanced(self):
        """Test when everyone is balanced"""
        balances = {
            'user1': 0.0,
            'user2': 0.0,
        }
        
        settlements = calculate_settlements(balances)
        
        assert len(settlements) == 0
