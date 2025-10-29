from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.models import HouseholdMember

def require_household_member(f):
    """Decorator to check if user is a member of the household"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        household_id = kwargs.get('household_id')
        
        if not household_id:
            return jsonify({'error': 'Household ID required'}), 400
        
        member = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not member:
            return jsonify({'error': 'Not a member of this household'}), 403
        
        return f(*args, **kwargs)
    
    return decorated_function

def require_household_admin(f):
    """Decorator to check if user is an admin of the household"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        household_id = kwargs.get('household_id')
        
        if not household_id:
            return jsonify({'error': 'Household ID required'}), 400
        
        member = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id,
            role='admin'
        ).first()
        
        if not member:
            return jsonify({'error': 'Admin access required'}), 403
        
        return f(*args, **kwargs)
    
    return decorated_function
