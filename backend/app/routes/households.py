from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Household, HouseholdMember, User
from app.schemas import HouseholdSchema
import uuid
import secrets

bp = Blueprint('households', __name__, url_prefix='/api/households')
household_schema = HouseholdSchema()
households_schema = HouseholdSchema(many=True)

@bp.route('/', methods=['GET'])
@jwt_required()
def get_households():
    """Get all households for current user"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get all household memberships for user
        memberships = HouseholdMember.query.filter_by(user_id=current_user_id).all()
        household_ids = [m.household_id for m in memberships]
        households = Household.query.filter(Household.id.in_(household_ids)).all()
        
        return jsonify({'households': households_schema.dump(households)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/', methods=['POST'])
@jwt_required()
def create_household():
    """Create a new household"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Generate unique invite code
        invite_code = secrets.token_urlsafe(8)
        
        # Create household
        household = Household(
            id=str(uuid.uuid4()),
            name=data['name'],
            created_by=current_user_id,
            invite_code=invite_code
        )
        
        db.session.add(household)
        
        # Add creator as admin member
        member = HouseholdMember(
            id=str(uuid.uuid4()),
            household_id=household.id,
            user_id=current_user_id,
            role='admin'
        )
        
        db.session.add(member)
        db.session.commit()
        
        return jsonify({
            'message': 'Household created successfully',
            'household': household_schema.dump(household)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/join', methods=['POST'])
@jwt_required()
def join_household():
    """Join a household using invite code"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        invite_code = data.get('invite_code')
        
        if not invite_code:
            return jsonify({'error': 'invite_code required'}), 400
        
        household = Household.query.filter_by(invite_code=invite_code).first()
        
        if not household:
            return jsonify({'error': 'Invalid invite code'}), 404
        
        # Check if already a member
        existing = HouseholdMember.query.filter_by(
            household_id=household.id,
            user_id=current_user_id
        ).first()
        
        if existing:
            return jsonify({'error': 'Already a member of this household'}), 400
        
        # Add as member
        member = HouseholdMember(
            id=str(uuid.uuid4()),
            household_id=household.id,
            user_id=current_user_id,
            role='member'
        )
        
        db.session.add(member)
        db.session.commit()
        
        return jsonify({
            'message': 'Joined household successfully',
            'household': household_schema.dump(household)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<household_id>/members', methods=['GET'])
@jwt_required()
def get_household_members(household_id):
    """Get all members of a household"""
    try:
        current_user_id = get_jwt_identity()
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        members = HouseholdMember.query.filter_by(household_id=household_id).all()
        member_data = []
        
        for member in members:
            user = User.query.get(member.user_id)
            member_data.append({
                'user_id': member.user_id,
                'name': user.name,
                'email': user.email,
                'role': member.role,
                'joined_at': member.joined_at
            })
        
        return jsonify({'members': member_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<household_id>', methods=['GET'])
@jwt_required()
def get_household(household_id):
    """Get household details"""
    try:
        current_user_id = get_jwt_identity()
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        household = Household.query.get(household_id)
        if not household:
            return jsonify({'error': 'Household not found'}), 404
        
        return jsonify({'household': household_schema.dump(household)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<household_id>/leave', methods=['POST'])
@jwt_required()
def leave_household(household_id):
    """Leave a household"""
    try:
        current_user_id = get_jwt_identity()
        
        member = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not member:
            return jsonify({'error': 'Not a member of this household'}), 404
        
        # Check if user is the last admin
        if member.role == 'admin':
            admin_count = HouseholdMember.query.filter_by(
                household_id=household_id,
                role='admin'
            ).count()
            
            if admin_count <= 1:
                return jsonify({'error': 'Cannot leave as the last admin'}), 400
        
        db.session.delete(member)
        db.session.commit()
        
        return jsonify({'message': 'Successfully left household'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
