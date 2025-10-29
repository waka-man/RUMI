from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import joinedload
from app import db
from app.models import (
    Expense, ExpenseApproval, DeletionApproval, HouseholdMember, LineItem, User,
    ExpenseEditHistory, ExpenseDeletionHistory
)
from app.schemas import ExpenseSchema
from datetime import datetime
import uuid

bp = Blueprint('expenses', __name__, url_prefix='/api/expenses')
expense_schema = ExpenseSchema()
expenses_schema = ExpenseSchema(many=True)

@bp.route('/', methods=['GET'])
@jwt_required()
def get_expenses():
    """Get all expenses for user's household(s) with search, filter, sort, and pagination"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        
        # Get user's households
        user_households = HouseholdMember.query.filter_by(user_id=current_user_id).all()
        household_ids = [m.household_id for m in user_households]
        
        if not household_ids:
            return jsonify({
                'expenses': [], 
                'pagination': {
                    'total': 0, 
                    'page': 1, 
                    'per_page': 20, 
                    'pages': 0,
                    'has_next': False,
                    'has_prev': False
                }
            }), 200
        
        # Start building query
        query = Expense.query
        
        # Filter by household
        if household_id:
            # Verify user is member
            if household_id not in household_ids:
                return jsonify({'error': 'Unauthorized'}), 403
            query = query.filter(Expense.household_id == household_id)
        else:
            query = query.filter(Expense.household_id.in_(household_ids))
        
        # Search filter (expense_name, description, category)
        search = request.args.get('search', '').strip()
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(
                db.or_(
                    Expense.expense_name.ilike(search_pattern),
                    Expense.description.ilike(search_pattern),
                    Expense.category.ilike(search_pattern)
                )
            )
        
        # Date range filters
        date_from = request.args.get('date_from')
        if date_from:
            query = query.filter(Expense.date >= date_from)
        
        date_to = request.args.get('date_to')
        if date_to:
            query = query.filter(Expense.date <= date_to)
        
        # Category filter
        category = request.args.get('category')
        if category:
            query = query.filter(Expense.category == category)
        
        # Payer filter
        payer_id = request.args.get('payer_id')
        if payer_id:
            query = query.filter(Expense.paid_by == payer_id)
        
        # Amount range filters
        min_amount = request.args.get('min_amount')
        if min_amount:
            query = query.filter(Expense.amount >= float(min_amount))
        
        max_amount = request.args.get('max_amount')
        if max_amount:
            query = query.filter(Expense.amount <= float(max_amount))
        
        # Status filter
        status = request.args.get('status')
        if status:
            query = query.filter(Expense.status == status)
        
        # Sorting
        sort_by = request.args.get('sort_by', 'date')
        sort_order = request.args.get('sort_order', 'desc')
        
        sort_field = {
            'date': Expense.date,
            'amount': Expense.amount,
            'name': Expense.expense_name,
            'category': Expense.category,
            'payer': Expense.paid_by
        }.get(sort_by, Expense.date)
        
        if sort_order == 'asc':
            query = query.order_by(sort_field.asc())
        else:
            query = query.order_by(sort_field.desc())
        
        # Pagination
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', 20)), 100)  # Max 100 items per page
        
        # Get total count before pagination
        total = query.count()
        
        # Apply pagination
        expenses = query.offset((page - 1) * per_page).limit(per_page)\
            .options(joinedload(Expense.approvals))\
            .options(joinedload(Expense.deletion_approvals))\
            .options(joinedload(Expense.payer))\
            .options(joinedload(Expense.household))\
            .options(joinedload(Expense.edit_history).joinedload(ExpenseEditHistory.editor))\
            .all()
        
        # Build user cache for approvals
        user_ids = set()
        for expense in expenses:
            for approval in expense.approvals:
                user_ids.add(approval.user_id)
            for del_approval in expense.deletion_approvals:
                user_ids.add(del_approval.user_id)
        
        if user_ids:
            users = User.query.filter(User.id.in_(user_ids)).all()
            user_cache = {user.id: user.name for user in users}
            
            # Attach user cache to approvals for schema access
            for expense in expenses:
                for approval in expense.approvals:
                    approval._user_cache = user_cache
                for del_approval in expense.deletion_approvals:
                    del_approval._user_cache = user_cache
        
        # Calculate pagination metadata
        pages = max((total + per_page - 1) // per_page, 0) if total > 0 else 0  # Ceiling division
        
        return jsonify({
            'expenses': expenses_schema.dump(expenses),
            'pagination': {
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': pages,
                'has_next': page < pages if pages > 0 else False,
                'has_prev': page > 1
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/', methods=['POST'])
@jwt_required()
def create_expense():
    """Create a new expense"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        errors = expense_schema.validate(data)
        if errors:
            return jsonify({'error': 'Validation failed', 'details': errors}), 400
        
        # Verify user is member of household
        membership = HouseholdMember.query.filter_by(
            household_id=data['household_id'],
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Create expense
        expense = Expense(
            id=str(uuid.uuid4()),
            household_id=data['household_id'],
            paid_by=data['paid_by'],
            amount=data['amount'],
            expense_name=data['expense_name'],
            description=data.get('description'),
            category=data.get('category'),
            date=data['date'],
            receipt_url=data.get('receipt_url'),
            status='pending'
        )
        
        db.session.add(expense)
        
        # Update or create line item
        line_item = LineItem.query.filter_by(
            household_id=data['household_id'],
            expense_name=data['expense_name']
        ).first()
        
        if line_item:
            line_item.usage_count += 1
            line_item.last_used = datetime.utcnow()
        else:
            line_item = LineItem(
                id=str(uuid.uuid4()),
                household_id=data['household_id'],
                expense_name=data['expense_name'],
                category=data.get('category'),
                usage_count=1
            )
            db.session.add(line_item)
        
        # Create approval records for all household members
        members = HouseholdMember.query.filter_by(household_id=data['household_id']).all()
        for member in members:
            approval = ExpenseApproval(
                id=str(uuid.uuid4()),
                expense_id=expense.id,
                user_id=member.user_id,
                status='approved' if member.user_id == current_user_id else 'pending'
            )
            db.session.add(approval)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Expense created successfully',
            'expense': expense_schema.dump(expense)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>/approve', methods=['POST'])
@jwt_required()
def approve_expense(expense_id):
    """Approve or reject an expense"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        status = data.get('status', 'approved')  # approved or rejected
        reason = data.get('reason')
        
        approval = ExpenseApproval.query.filter_by(
            expense_id=expense_id,
            user_id=current_user_id
        ).first()
        
        if not approval:
            return jsonify({'error': 'Approval not found'}), 404
        
        approval.status = status
        approval.reason = reason
        approval.approved_at = datetime.utcnow()
        
        # Check if all approvals are done
        all_approvals = ExpenseApproval.query.filter_by(expense_id=expense_id).all()
        if all(a.status == 'approved' for a in all_approvals):
            expense = Expense.query.get(expense_id)
            expense.status = 'approved'
        elif any(a.status == 'rejected' for a in all_approvals):
            expense = Expense.query.get(expense_id)
            expense.status = 'disputed'
        
        db.session.commit()
        
        return jsonify({'message': 'Approval updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/line-items/<household_id>', methods=['GET'])
@jwt_required()
def get_line_items(household_id):
    """Get all line items (expense names) for autocomplete"""
    try:
        current_user_id = get_jwt_identity()
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        line_items = LineItem.query.filter_by(household_id=household_id)\
            .order_by(LineItem.usage_count.desc()).all()
        
        items = [{
            'expense_name': item.expense_name,
            'category': item.category,
            'usage_count': item.usage_count
        } for item in line_items]
        
        return jsonify({'line_items': items}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>', methods=['GET'])
@jwt_required()
def get_expense(expense_id):
    """Get a single expense"""
    try:
        current_user_id = get_jwt_identity()
        
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=expense.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify({'expense': expense_schema.dump(expense)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>', methods=['PUT'])
@jwt_required()
def update_expense(expense_id):
    """Update an expense (resets approvals)"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate that change_reason is provided and within limit
        change_reason = data.get('change_reason', '').strip()
        if not change_reason:
            return jsonify({'error': 'Reason for change is required'}), 400
        if len(change_reason) > 250:
            return jsonify({'error': 'Reason must be 250 characters or less'}), 400
        
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=expense.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Track changes for audit history
        changes = []
        
        # Update expense fields and log changes
        if 'amount' in data and str(expense.amount) != str(data['amount']):
            changes.append({
                'field': 'amount',
                'old': str(expense.amount),
                'new': str(data['amount'])
            })
            expense.amount = data['amount']
            
        if 'expense_name' in data and expense.expense_name != data['expense_name']:
            changes.append({
                'field': 'expense_name',
                'old': expense.expense_name,
                'new': data['expense_name']
            })
            expense.expense_name = data['expense_name']
            
        if 'description' in data and expense.description != data.get('description'):
            changes.append({
                'field': 'description',
                'old': expense.description or '',
                'new': data.get('description') or ''
            })
            expense.description = data['description']
            
        if 'category' in data and expense.category != data.get('category'):
            changes.append({
                'field': 'category',
                'old': expense.category or '',
                'new': data.get('category') or ''
            })
            expense.category = data['category']
            
        if 'date' in data and str(expense.date) != str(data['date']):
            changes.append({
                'field': 'date',
                'old': str(expense.date),
                'new': str(data['date'])
            })
            expense.date = data['date']
            
        if 'receipt_url' in data and expense.receipt_url != data.get('receipt_url'):
            changes.append({
                'field': 'receipt_url',
                'old': expense.receipt_url or '',
                'new': data.get('receipt_url') or ''
            })
            expense.receipt_url = data['receipt_url']
        
        # Log all changes to audit history
        for change in changes:
            edit_history = ExpenseEditHistory(
                id=str(uuid.uuid4()),
                expense_id=expense_id,
                edited_by=current_user_id,
                edited_at=datetime.utcnow(),
                field_name=change['field'],
                old_value=change['old'],
                new_value=change['new'],
                change_reason=change_reason
            )
            db.session.add(edit_history)
        
        # Reset status to pending
        expense.status = 'pending'
        expense.updated_at = datetime.utcnow()
        
        # Reset all approvals to pending (except current user)
        approvals = ExpenseApproval.query.filter_by(expense_id=expense_id).all()
        for approval in approvals:
            if approval.user_id == current_user_id:
                approval.status = 'approved'
                approval.approved_at = datetime.utcnow()
            else:
                approval.status = 'pending'
                approval.approved_at = None
                approval.reason = None
        
        db.session.commit()
        
        return jsonify({
            'message': 'Expense updated successfully',
            'expense': expense_schema.dump(expense),
            'changes_logged': len(changes)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>', methods=['DELETE'])
@jwt_required()
def delete_expense(expense_id):
    """Request deletion of an expense (requires approval from other members)"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        # Validate that deletion_reason is provided and within limit
        deletion_reason = data.get('deletion_reason', '').strip()
        if not deletion_reason:
            return jsonify({'error': 'Reason for deletion is required'}), 400
        if len(deletion_reason) > 250:
            return jsonify({'error': 'Reason must be 250 characters or less'}), 400
        
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=expense.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Check if deletion already requested
        if expense.status == 'pending_deletion':
            return jsonify({'error': 'Deletion already requested'}), 400
        
        # Mark expense as pending deletion and store reason
        expense.status = 'pending_deletion'
        expense.deletion_requested_by = current_user_id
        expense.deletion_requested_at = datetime.utcnow()
        expense.deletion_reason = deletion_reason
        
        # Create deletion approval records for all household members (except requester)
        members = HouseholdMember.query.filter_by(household_id=expense.household_id).all()
        for member in members:
            deletion_approval = DeletionApproval(
                id=str(uuid.uuid4()),
                expense_id=expense.id,
                user_id=member.user_id,
                status='approved' if member.user_id == current_user_id else 'pending'
            )
            db.session.add(deletion_approval)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Deletion request created. Waiting for approval from other members.',
            'expense': expense_schema.dump(expense)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>/approve-deletion', methods=['POST'])
@jwt_required()
def approve_deletion(expense_id):
    """Approve or reject a deletion request"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json() or {}
        status = data.get('status', 'approved')  # approved or rejected
        
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        if expense.status != 'pending_deletion':
            return jsonify({'error': 'No pending deletion request for this expense'}), 400
        
        # Find deletion approval for current user
        deletion_approval = DeletionApproval.query.filter_by(
            expense_id=expense_id,
            user_id=current_user_id
        ).first()
        
        if not deletion_approval:
            return jsonify({'error': 'Deletion approval not found'}), 404
        
        # Update approval status
        deletion_approval.status = status
        deletion_approval.approved_at = datetime.utcnow()
        
        # Check if all approvals are done
        all_approvals = DeletionApproval.query.filter_by(expense_id=expense_id).all()
        
        if any(a.status == 'rejected' for a in all_approvals):
            # Deletion rejected - restore previous status
            # We need to restore to the status before deletion was requested
            # For simplicity, we'll restore to 'approved' if it was approved before
            # Check expense approvals to determine original status
            expense_approvals = ExpenseApproval.query.filter_by(expense_id=expense_id).all()
            if all(a.status == 'approved' for a in expense_approvals):
                expense.status = 'approved'
            else:
                expense.status = 'pending'
            
            expense.deletion_requested_by = None
            expense.deletion_requested_at = None
            expense.deletion_reason = None
            
            # Clean up deletion approvals
            DeletionApproval.query.filter_by(expense_id=expense_id).delete()
            
        elif all(a.status == 'approved' for a in all_approvals):
            # All members approved - save to deletion history before deleting
            deletion_history = ExpenseDeletionHistory(
                id=str(uuid.uuid4()),
                expense_id=expense.id,
                household_id=expense.household_id,
                paid_by=expense.paid_by,
                amount=expense.amount,
                expense_name=expense.expense_name,
                description=expense.description,
                category=expense.category,
                date=expense.date,
                deleted_by=current_user_id,
                deleted_at=datetime.utcnow(),
                deletion_reason=expense.deletion_reason or 'No reason provided',
                original_created_at=expense.created_at
            )
            db.session.add(deletion_history)
            
            # Delete deletion approvals and expense
            DeletionApproval.query.filter_by(expense_id=expense_id).delete()
            db.session.delete(expense)
        
        db.session.commit()
        
        if expense in db.session:
            return jsonify({
                'message': 'Deletion approval updated successfully',
                'expense': expense_schema.dump(expense)
            }), 200
        else:
            return jsonify({
                'message': 'Expense deleted successfully',
                'deleted': True
            }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>/cancel-deletion', methods=['POST'])
@jwt_required()
def cancel_deletion(expense_id):
    """Cancel a deletion request (only by the requester)"""
    try:
        current_user_id = get_jwt_identity()
        
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        if expense.status != 'pending_deletion':
            return jsonify({'error': 'No pending deletion request for this expense'}), 400
        
        if expense.deletion_requested_by != current_user_id:
            return jsonify({'error': 'Only the requester can cancel deletion'}), 403
        
        # Restore previous status
        expense_approvals = ExpenseApproval.query.filter_by(expense_id=expense_id).all()
        if all(a.status == 'approved' for a in expense_approvals):
            expense.status = 'approved'
        else:
            expense.status = 'pending'
        
        expense.deletion_requested_by = None
        expense.deletion_requested_at = None
        expense.deletion_reason = None
        
        # Clean up deletion approvals
        DeletionApproval.query.filter_by(expense_id=expense_id).delete()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Deletion request cancelled',
            'expense': expense_schema.dump(expense)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<expense_id>/history', methods=['GET'])
@jwt_required()
def get_expense_history(expense_id):
    """Get edit history for an expense"""
    try:
        current_user_id = get_jwt_identity()
        
        # Verify expense exists and user has access
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Verify user is member of household
        membership = HouseholdMember.query.filter_by(
            household_id=expense.household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get edit history
        from app.schemas import ExpenseEditHistorySchema
        edit_history_schema = ExpenseEditHistorySchema(many=True)
        
        edit_history = ExpenseEditHistory.query.filter_by(
            expense_id=expense_id
        ).order_by(ExpenseEditHistory.edited_at.desc()).all()
        
        return jsonify({
            'expense_id': expense_id,
            'expense_name': expense.expense_name,
            'edit_history': edit_history_schema.dump(edit_history)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/deleted-history', methods=['GET'])
@jwt_required()
def get_deleted_expenses():
    """Get deletion history for user's households"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user's households
        memberships = HouseholdMember.query.filter_by(user_id=current_user_id).all()
        household_ids = [m.household_id for m in memberships]
        
        if not household_ids:
            return jsonify({'deleted_expenses': []}), 200
        
        # Get deletion history
        from app.schemas import ExpenseDeletionHistorySchema
        deletion_history_schema = ExpenseDeletionHistorySchema(many=True)
        
        deleted_expenses = ExpenseDeletionHistory.query.filter(
            ExpenseDeletionHistory.household_id.in_(household_ids)
        ).order_by(ExpenseDeletionHistory.deleted_at.desc()).all()
        
        return jsonify({
            'deleted_expenses': deletion_history_schema.dump(deleted_expenses)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/dashboard-recent', methods=['GET'])
@jwt_required()
def get_dashboard_recent():
    """Get recent expenses for dashboard display"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user's households
        memberships = HouseholdMember.query.filter_by(user_id=current_user_id).all()
        household_ids = [m.household_id for m in memberships]
        
        if not household_ids:
            return jsonify({'expenses': []}), 200
        
        # Get last 10 expenses, sorted by date (most recent first)
        expenses = Expense.query.filter(Expense.household_id.in_(household_ids))\
            .order_by(Expense.date.desc())\
            .limit(10)\
            .options(joinedload(Expense.approvals))\
            .options(joinedload(Expense.deletion_approvals))\
            .options(joinedload(Expense.payer))\
            .options(joinedload(Expense.household))\
            .all()
        
        # Build user cache for approvals
        user_ids = set()
        for expense in expenses:
            for approval in expense.approvals:
                user_ids.add(approval.user_id)
            for del_approval in expense.deletion_approvals:
                user_ids.add(del_approval.user_id)
        
        if user_ids:
            users = User.query.filter(User.id.in_(user_ids)).all()
            user_cache = {user.id: user.name for user in users}
            
            for expense in expenses:
                for approval in expense.approvals:
                    approval._user_cache = user_cache
                for del_approval in expense.deletion_approvals:
                    del_approval._user_cache = user_cache
        
        return jsonify({'expenses': expenses_schema.dump(expenses)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    """Get all unique categories for a household"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        
        if not household_id:
            return jsonify({'error': 'household_id is required'}), 400
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get unique categories with usage count
        categories = db.session.query(
            Expense.category,
            db.func.count(Expense.id).label('count')
        ).filter(
            Expense.household_id == household_id,
            Expense.category.isnot(None),
            Expense.category != ''
        ).group_by(
            Expense.category
        ).order_by(
            db.desc('count')
        ).all()
        
        result = [{'category': cat, 'count': count} for cat, count in categories]
        
        return jsonify({'categories': result}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/payers', methods=['GET'])
@jwt_required()
def get_payers():
    """Get all users who have paid expenses in a household"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        
        if not household_id:
            return jsonify({'error': 'household_id is required'}), 400
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get unique payers with expense count
        payers = db.session.query(
            User.id,
            User.name,
            db.func.count(Expense.id).label('expense_count')
        ).join(
            Expense, Expense.paid_by == User.id
        ).filter(
            Expense.household_id == household_id
        ).group_by(
            User.id, User.name
        ).order_by(
            db.desc('expense_count')
        ).all()
        
        result = [
            {
                'user_id': user_id,
                'name': name,
                'expense_count': count
            } for user_id, name, count in payers
        ]
        
        return jsonify({'payers': result}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_expense_stats():
    """Get expense statistics for a household"""
    try:
        current_user_id = get_jwt_identity()
        household_id = request.args.get('household_id')
        
        if not household_id:
            return jsonify({'error': 'household_id is required'}), 400
        
        # Verify user is member
        membership = HouseholdMember.query.filter_by(
            household_id=household_id,
            user_id=current_user_id
        ).first()
        
        if not membership:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get statistics
        stats_query = db.session.query(
            db.func.count(Expense.id).label('total_expenses'),
            db.func.sum(Expense.amount).label('total_amount'),
            db.func.avg(Expense.amount).label('avg_amount'),
            db.func.min(Expense.date).label('earliest_date'),
            db.func.max(Expense.date).label('latest_date')
        ).filter(
            Expense.household_id == household_id
        ).first()
        
        # Get most common category
        most_common = db.session.query(
            Expense.category,
            db.func.count(Expense.id).label('count')
        ).filter(
            Expense.household_id == household_id,
            Expense.category.isnot(None),
            Expense.category != ''
        ).group_by(
            Expense.category
        ).order_by(
            db.desc('count')
        ).first()
        
        result = {
            'total_expenses': stats_query.total_expenses or 0,
            'total_amount': float(stats_query.total_amount) if stats_query.total_amount else 0,
            'avg_amount': float(stats_query.avg_amount) if stats_query.avg_amount else 0,
            'most_common_category': most_common[0] if most_common else None,
            'date_range': {
                'earliest': stats_query.earliest_date.isoformat() if stats_query.earliest_date else None,
                'latest': stats_query.latest_date.isoformat() if stats_query.latest_date else None
            }
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

