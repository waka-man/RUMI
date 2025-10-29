from datetime import datetime
from app import db
import bcrypt

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=True)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    email_verification_token = db.Column(db.String(255), nullable=True)
    email_verification_expires = db.Column(db.DateTime, nullable=True)
    password_reset_token = db.Column(db.String(255), nullable=True)
    password_reset_expires = db.Column(db.DateTime, nullable=True)
    last_password_change = db.Column(db.DateTime, nullable=True)
    notification_preferences = db.Column(db.JSON, default={
        'expense_added': True,
        'approval_needed': True,
        'settlement_due': True,
        'password_changed': True
    })
    profile_completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    households_created = db.relationship('Household', backref='creator', lazy=True)
    household_memberships = db.relationship('HouseholdMember', backref='user', lazy=True)
    expenses_paid = db.relationship('Expense', foreign_keys='Expense.paid_by', backref='payer', lazy=True)
    deletion_requests = db.relationship('Expense', foreign_keys='Expense.deletion_requested_by', backref='deletion_requester', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

class Household(db.Model):
    __tablename__ = 'households'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    invite_code = db.Column(db.String(50), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    members = db.relationship('HouseholdMember', backref='household', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='household', lazy=True, cascade='all, delete-orphan')
    line_items = db.relationship('LineItem', backref='household', lazy=True, cascade='all, delete-orphan')

class HouseholdMember(db.Model):
    __tablename__ = 'household_members'
    
    id = db.Column(db.String(36), primary_key=True)
    household_id = db.Column(db.String(36), db.ForeignKey('households.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.String(20), default='member')  # admin or member
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

class Expense(db.Model):
    __tablename__ = 'expenses'
    
    id = db.Column(db.String(36), primary_key=True)
    household_id = db.Column(db.String(36), db.ForeignKey('households.id'), nullable=False)
    paid_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    expense_name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(250))
    category = db.Column(db.String(100))
    date = db.Column(db.Date, nullable=False)
    receipt_url = db.Column(db.String(500))
    status = db.Column(db.String(20), default='pending')  # pending, approved, disputed, archived, pending_deletion
    deletion_requested_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    deletion_requested_at = db.Column(db.DateTime)
    deletion_reason = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    approvals = db.relationship('ExpenseApproval', backref='expense', lazy=True, cascade='all, delete-orphan')

class ExpenseApproval(db.Model):
    __tablename__ = 'expense_approvals'
    
    id = db.Column(db.String(36), primary_key=True)
    expense_id = db.Column(db.String(36), db.ForeignKey('expenses.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    reason = db.Column(db.Text)
    approved_at = db.Column(db.DateTime)

class DeletionApproval(db.Model):
    __tablename__ = 'deletion_approvals'
    
    id = db.Column(db.String(36), primary_key=True)
    expense_id = db.Column(db.String(36), db.ForeignKey('expenses.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    approved_at = db.Column(db.DateTime)
    
    # Relationships
    expense = db.relationship('Expense', backref='deletion_approvals', foreign_keys=[expense_id])

class LineItem(db.Model):
    __tablename__ = 'line_items'
    
    id = db.Column(db.String(36), primary_key=True)
    household_id = db.Column(db.String(36), db.ForeignKey('households.id'), nullable=False)
    expense_name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(100))
    usage_count = db.Column(db.Integer, default=1)
    last_used = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('household_id', 'expense_name', name='unique_expense_name_per_household'),)

class Settlement(db.Model):
    __tablename__ = 'settlements'
    
    id = db.Column(db.String(36), primary_key=True)
    household_id = db.Column(db.String(36), db.ForeignKey('households.id'), nullable=False)
    from_user = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    to_user = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    settled_at = db.Column(db.DateTime, default=datetime.utcnow)
    confirmed_by = db.Column(db.JSON)  # Array of user IDs who confirmed
    
    # New fields for enhanced workflow
    status = db.Column(db.String(20), default='pending', nullable=False)  # pending, confirmed, completed, cancelled
    payment_method = db.Column(db.String(50))  # cash, bank_transfer, mobile_money, venmo, paypal, other
    payment_reference = db.Column(db.String(255))  # Transaction ID, reference number
    proof_url = db.Column(db.String(500))  # Receipt/screenshot URL
    notes = db.Column(db.Text)  # Additional notes
    confirmed_at = db.Column(db.DateTime)  # When receiver confirmed receipt
    completed_at = db.Column(db.DateTime)  # When settlement fully completed
    cancelled_at = db.Column(db.DateTime)
    cancelled_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    cancellation_reason = db.Column(db.Text)
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    household = db.relationship('Household', backref='settlements')
    from_user_rel = db.relationship('User', foreign_keys=[from_user], backref='settlements_from')
    to_user_rel = db.relationship('User', foreign_keys=[to_user], backref='settlements_to')
    creator = db.relationship('User', foreign_keys=[created_by], backref='settlements_created')
    canceller = db.relationship('User', foreign_keys=[cancelled_by], backref='settlements_cancelled')
    comments = db.relationship('SettlementComment', backref='settlement', lazy=True, cascade='all, delete-orphan')

class SettlementComment(db.Model):
    __tablename__ = 'settlement_comments'
    
    id = db.Column(db.String(36), primary_key=True)
    settlement_id = db.Column(db.String(36), db.ForeignKey('settlements.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = db.relationship('User', backref='settlement_comments')

class ExpenseEditHistory(db.Model):
    __tablename__ = 'expense_edit_history'
    
    id = db.Column(db.String(36), primary_key=True)
    expense_id = db.Column(db.String(36), db.ForeignKey('expenses.id', ondelete='CASCADE'), nullable=False)
    edited_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    edited_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    field_name = db.Column(db.String(100), nullable=False)
    old_value = db.Column(db.Text)
    new_value = db.Column(db.Text)
    change_reason = db.Column(db.Text)
    
    # Relationships
    expense = db.relationship('Expense', backref=db.backref('edit_history', order_by='ExpenseEditHistory.edited_at.desc()'))
    editor = db.relationship('User', backref='expense_edits')

class ExpenseDeletionHistory(db.Model):
    __tablename__ = 'expense_deletion_history'
    
    id = db.Column(db.String(36), primary_key=True)
    expense_id = db.Column(db.String(36), nullable=False)  # Not FK since expense is deleted
    household_id = db.Column(db.String(36), db.ForeignKey('households.id'), nullable=False)
    paid_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    expense_name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(250))
    category = db.Column(db.String(100))
    date = db.Column(db.Date, nullable=False)
    deleted_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    deletion_reason = db.Column(db.Text)
    original_created_at = db.Column(db.DateTime, nullable=False)
    
    # Relationships
    household = db.relationship('Household', backref='deleted_expenses')
    payer = db.relationship('User', foreign_keys=[paid_by], backref='paid_deleted_expenses')
    deleter = db.relationship('User', foreign_keys=[deleted_by], backref='deleted_expenses')
