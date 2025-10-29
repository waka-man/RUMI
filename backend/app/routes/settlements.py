from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Settlement, Expense, HouseholdMember, User, SettlementComment
from app.schemas import (
    SettlementSchema, CreateSettlementSchema, MarkPaidSchema, 
    ConfirmReceiptSchema, CancelSettlementSchema, SettlementCommentSchema, AddCommentSchema
)
from app.utils.calculations import calculate_balances, calculate_settlements
from marshmallow import ValidationError
from datetime import datetime, date
import uuid

bp = Blueprint('settlements', __name__, url_prefix='/api/settlements')

# Schema instances
settlement_schema = SettlementSchema()
settlements_schema = SettlementSchema(many=True)
create_settlement_schema = CreateSettlementSchema()
mark_paid_schema = MarkPaidSchema()
confirm_receipt_schema = ConfirmReceiptSchema()
cancel_settlement_schema = CancelSettlementSchema()
settlement_comment_schema = SettlementCommentSchema()
settlement_comments_schema = SettlementCommentSchema(many=True)
add_comment_schema = AddCommentSchema()

@bp.route('/balances', methods=['GET'])
@jwt_required()
def get_balances():
    """Calculate current balances for a household with optional period filtering"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        include_settled = request.args.get('include_settled', 'false').lower() == 'true'
        
        if not household_id:
            return jsonify({'error': 'household_id required'}), 400
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Build query for approved expenses
        query = Expense.query.filter_by(household_id=household_id, status='approved')
        
        # Apply date filters if provided
        if date_from:
            query = query.filter(Expense.date >= date_from)
        if date_to:
            query = query.filter(Expense.date <= date_to)
        
        expenses = query.all()
        
        # Get household members
        members = HouseholdMember.query.filter_by(household_id=household_id).all()
        
        # Calculate balances and settlement suggestions
        balances = calculate_balances(expenses, members)
        settlement_suggestions = calculate_settlements(balances)
        
        # Get pending settlements from database
        pending_settlements_query = Settlement.query.filter_by(
            household_id=household_id,
            status='pending'
        )
        
        if not include_settled:
            pending_settlements = pending_settlements_query.all()
        else:
            pending_settlements = Settlement.query.filter_by(household_id=household_id).all()
        
        # Add user names to balances
        balance_with_names = {}
        total_owed = 0
        total_owed_to_you = 0
        
        for user_id, balance in balances.items():
            user = User.query.get(user_id)
            balance_with_names[user_id] = {
                'balance': float(balance),
                'name': user.name if user else 'Unknown'
            }
            
            # Calculate totals
            if user_id == current_user_id:
                if balance < 0:
                    total_owed = abs(float(balance))
                elif balance > 0:
                    total_owed_to_you = float(balance)
        
        # Add user names to settlement suggestions
        settlements_with_names = []
        for settlement in settlement_suggestions:
            from_user = User.query.get(settlement['from_user'])
            to_user = User.query.get(settlement['to_user'])
            settlements_with_names.append({
                'from_user_id': settlement['from_user'],
                'from_user_name': from_user.name if from_user else 'Unknown',
                'to_user_id': settlement['to_user'],
                'to_user_name': to_user.name if to_user else 'Unknown',
                'amount': float(settlement['amount'])
            })
        
        # Calculate settled amount
        settled_amount = sum(float(s.amount) for s in pending_settlements if s.status == 'completed')
        
        # Determine period
        period = {}
        if date_from or date_to:
            period = {
                'start': date_from,
                'end': date_to
            }
        elif expenses:
            period = {
                'start': str(min(e.date for e in expenses)),
                'end': str(max(e.date for e in expenses))
            }
        
        return jsonify({
            'balances': balance_with_names,
            'settlements': settlements_with_names,
            'pending_settlements': settlements_schema.dump(pending_settlements),
            'period': period,
            'total_owed': total_owed,
            'total_owed_to_you': total_owed_to_you,
            'settled_amount': settled_amount
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/', methods=['POST'])
@jwt_required()
def create_settlement():
    """Create a new settlement"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        try:
            validated_data = create_settlement_schema.load(data)
        except ValidationError as err:
            return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400
        
        # Verify user is member of household
        membership = HouseholdMember.query.filter_by(
            household_id=validated_data['household_id'],
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Verify from_user and to_user are members
        from_member = HouseholdMember.query.filter_by(
            household_id=validated_data['household_id'],
            user_id=validated_data['from_user']
        ).first()
        
        to_member = HouseholdMember.query.filter_by(
            household_id=validated_data['household_id'],
            user_id=validated_data['to_user']
        ).first()
        
        if not from_member or not to_member:
            return jsonify({'error': 'Both users must be members of the household'}), 400
        
        # Create settlement
        settlement = Settlement(
            id=str(uuid.uuid4()),
            household_id=validated_data['household_id'],
            from_user=validated_data['from_user'],
            to_user=validated_data['to_user'],
            amount=validated_data['amount'],
            period_start=validated_data['period_start'],
            period_end=validated_data['period_end'],
            payment_method=validated_data.get('payment_method'),
            notes=validated_data.get('notes'),
            status='pending',
            created_by=current_user_id,
            confirmed_by=[]
        )
        
        db.session.add(settlement)
        db.session.commit()
        
        return jsonify({
            'message': 'Settlement created successfully',
            'settlement': settlement_schema.dump(settlement)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@bp.route('/<settlement_id>/mark-paid', methods=['PUT'])
@jwt_required()
def mark_paid(settlement_id):
    """Mark settlement as paid (by payer)"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        try:
            validated_data = mark_paid_schema.load(data)
        except ValidationError as err:
            return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400
        
        # Get settlement
        settlement = Settlement.query.get(settlement_id)
        if not settlement:
            return jsonify({'error': 'Settlement not found'}), 404
        
        # Verify user is the payer
        if settlement.from_user != current_user_id:
            return jsonify({'error': 'Only the payer can mark as paid'}), 403
        
        # Check if already paid
        if settlement.status != 'pending':
            return jsonify({'error': f'Settlement is already {settlement.status}'}), 400
        
        # Update settlement
        settlement.status = 'confirmed'
        settlement.payment_method = validated_data['payment_method']
        settlement.payment_reference = validated_data.get('payment_reference')
        settlement.proof_url = validated_data.get('proof_url')
        settlement.notes = validated_data.get('notes')
        settlement.updated_at = datetime.utcnow()
        
        # Add current user to confirmed_by if not already there
        confirmed_by = settlement.confirmed_by or []
        if current_user_id not in confirmed_by:
            confirmed_by.append(current_user_id)
            settlement.confirmed_by = confirmed_by
        
        db.session.commit()
        
        # TODO: Send email notification to receiver
        
        return jsonify({
            'message': 'Settlement marked as paid',
            'settlement': settlement_schema.dump(settlement)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@bp.route('/<settlement_id>/confirm', methods=['PUT'])
@jwt_required()
def confirm_receipt(settlement_id):
    """Confirm receipt of payment (by receiver)"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        # Validate input
        try:
            validated_data = confirm_receipt_schema.load(data)
        except ValidationError as err:
            return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400
        
        # Get settlement
        settlement = Settlement.query.get(settlement_id)
        if not settlement:
            return jsonify({'error': 'Settlement not found'}), 404
        
        # Verify user is the receiver
        if settlement.to_user != current_user_id:
            return jsonify({'error': 'Only the receiver can confirm receipt'}), 403
        
        # Check if in correct state
        if settlement.status not in ['pending', 'confirmed']:
            return jsonify({'error': f'Cannot confirm settlement with status {settlement.status}'}), 400
        
        # Update settlement
        settlement.status = 'completed'
        settlement.confirmed_at = datetime.utcnow()
        settlement.completed_at = datetime.utcnow()
        settlement.updated_at = datetime.utcnow()
        
        if validated_data.get('notes'):
            # Append to existing notes
            if settlement.notes:
                settlement.notes += f"\n\nReceiver note: {validated_data['notes']}"
            else:
                settlement.notes = f"Receiver note: {validated_data['notes']}"
        
        # Add current user to confirmed_by if not already there
        confirmed_by = settlement.confirmed_by or []
        if current_user_id not in confirmed_by:
            confirmed_by.append(current_user_id)
            settlement.confirmed_by = confirmed_by
        
        db.session.commit()
        
        # TODO: Send email notification to payer
        
        return jsonify({
            'message': 'Receipt confirmed successfully',
            'settlement': settlement_schema.dump(settlement)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@bp.route('/<settlement_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_settlement(settlement_id):
    """Cancel a pending settlement"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        try:
            validated_data = cancel_settlement_schema.load(data)
        except ValidationError as err:
            return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400
        
        # Get settlement
        settlement = Settlement.query.get(settlement_id)
        if not settlement:
            return jsonify({'error': 'Settlement not found'}), 404
        
        # Verify user is creator or involved party
        if settlement.created_by != current_user_id and settlement.from_user != current_user_id and settlement.to_user != current_user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Check if can be cancelled
        if settlement.status not in ['pending', 'confirmed']:
            return jsonify({'error': f'Cannot cancel settlement with status {settlement.status}'}), 400
        
        # Update settlement
        settlement.status = 'cancelled'
        settlement.cancelled_at = datetime.utcnow()
        settlement.cancelled_by = current_user_id
        settlement.cancellation_reason = validated_data['reason']
        settlement.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # TODO: Send email notification to other party
        
        return jsonify({
            'message': 'Settlement cancelled successfully',
            'settlement': settlement_schema.dump(settlement)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    """Get settlement history for a household with filters"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        status = request.args.get('status')
        user_id = request.args.get('user_id')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        if not household_id:
            return jsonify({'error': 'household_id required'}), 400
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Build query
        query = Settlement.query.filter_by(household_id=household_id)
        
        # Apply filters
        if status:
            query = query.filter_by(status=status)
        
        if user_id:
            query = query.filter(
                (Settlement.from_user == user_id) | (Settlement.to_user == user_id)
            )
        
        if date_from:
            query = query.filter(Settlement.period_start >= date_from)
        
        if date_to:
            query = query.filter(Settlement.period_end <= date_to)
        
        # Order by most recent first
        query = query.order_by(Settlement.created_at.desc())
        
        # Paginate
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        
        # Calculate summary stats
        all_settlements = Settlement.query.filter_by(household_id=household_id).all()
        total_settled = sum(float(s.amount) for s in all_settlements if s.status == 'completed')
        pending_count = sum(1 for s in all_settlements if s.status == 'pending')
        completed_count = sum(1 for s in all_settlements if s.status == 'completed')
        
        return jsonify({
            'settlements': settlements_schema.dump(paginated.items),
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages,
                'has_next': paginated.has_next,
                'has_prev': paginated.has_prev
            },
            'summary': {
                'total_settled': total_settled,
                'pending_count': pending_count,
                'completed_count': completed_count
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<settlement_id>/comments', methods=['GET'])
@jwt_required()
def get_comments(settlement_id):
    """Get all comments for a settlement"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get settlement
        settlement = Settlement.query.get(settlement_id)
        if not settlement:
            return jsonify({'error': 'Settlement not found'}), 404
        
        # Verify user is member of household
        membership = HouseholdMember.query.filter_by(
            household_id=settlement.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get comments
        comments = SettlementComment.query.filter_by(
            settlement_id=settlement_id
        ).order_by(SettlementComment.created_at.asc()).all()
        
        return jsonify({
            'comments': settlement_comments_schema.dump(comments)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<settlement_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(settlement_id):
    """Add a comment to a settlement"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate input
        try:
            validated_data = add_comment_schema.load(data)
        except ValidationError as err:
            return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400
        
        # Get settlement
        settlement = Settlement.query.get(settlement_id)
        if not settlement:
            return jsonify({'error': 'Settlement not found'}), 404
        
        # Verify user is member of household
        membership = HouseholdMember.query.filter_by(
            household_id=settlement.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Create comment
        comment = SettlementComment(
            id=str(uuid.uuid4()),
            settlement_id=settlement_id,
            user_id=current_user_id,
            comment=validated_data['comment']
        )
        
        db.session.add(comment)
        db.session.commit()
        
        return jsonify({
            'message': 'Comment added successfully',
            'comment': settlement_comment_schema.dump(comment)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


