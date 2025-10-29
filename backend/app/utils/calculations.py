# Calculation utilities for expense splitting and balance tracking

def calculate_balances(expenses, household_members):
    """
    Calculate who owes whom based on expenses
    Returns a dict with user balances
    """
    balances = {member.user_id: 0 for member in household_members}
    member_count = len(household_members)
    
    for expense in expenses:
        if expense.status != 'approved':
            continue
        
        # Equal split: each person should pay amount/member_count
        per_person = float(expense.amount) / member_count
        
        # Person who paid gets credited
        balances[expense.paid_by] += float(expense.amount)
        
        # Everyone (including payer) gets debited their share
        for member_id in balances.keys():
            balances[member_id] -= per_person
    
    return balances

def calculate_settlements(balances):
    """
    Calculate optimal settlements between users
    Returns a list of {from_user, to_user, amount} dicts
    """
    settlements = []
    
    # Separate creditors (owed money) and debtors (owe money)
    creditors = {k: v for k, v in balances.items() if v > 0.01}
    debtors = {k: -v for k, v in balances.items() if v < -0.01}
    
    # Match debtors with creditors
    for debtor_id, debt_amount in sorted(debtors.items(), key=lambda x: -x[1]):
        for creditor_id, credit_amount in sorted(creditors.items(), key=lambda x: -x[1]):
            if debt_amount <= 0.01 or credit_amount <= 0.01:
                continue
            
            settlement_amount = min(debt_amount, credit_amount)
            
            settlements.append({
                'from_user': debtor_id,
                'to_user': creditor_id,
                'amount': round(settlement_amount, 2)
            })
            
            debtors[debtor_id] -= settlement_amount
            creditors[creditor_id] -= settlement_amount
            debt_amount -= settlement_amount
    
    return settlements
