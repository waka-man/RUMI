from marshmallow import Schema, fields, validate, validates, ValidationError
import re

class UserSchema(Schema):
    id = fields.Str(dump_only=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=6))
    name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    username = fields.Str(validate=validate.Length(min=3, max=50))
    email_verified = fields.Bool(dump_only=True)
    notification_preferences = fields.Dict(dump_only=True)
    profile_completed = fields.Bool(dump_only=True)
    last_password_change = fields.DateTime(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class UserProfileSchema(Schema):
    """Schema for user profile updates"""
    username = fields.Str(validate=validate.Length(min=3, max=50))
    name = fields.Str(validate=validate.Length(min=1, max=255))
    email = fields.Email()
    
    @validates('username')
    def validate_username(self, value):
        """Validate username format - alphanumeric and underscores only"""
        if not re.match(r'^[a-zA-Z0-9_]+$', value):
            raise ValidationError('Username can only contain letters, numbers, and underscores')


class ChangePasswordSchema(Schema):
    """Schema for password change"""
    current_password = fields.Str(required=True, validate=validate.Length(min=1))
    new_password = fields.Str(required=True, validate=validate.Length(min=8))
    confirm_password = fields.Str(required=True, validate=validate.Length(min=8))
    
    @validates('new_password')
    def validate_password_strength(self, value):
        """Validate password meets strength requirements"""
        if not re.search(r'[A-Z]', value):
            raise ValidationError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', value):
            raise ValidationError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', value):
            raise ValidationError('Password must contain at least one number')


class ForgotPasswordSchema(Schema):
    """Schema for forgot password request"""
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    """Schema for password reset"""
    reset_token = fields.Str(required=True)
    new_password = fields.Str(required=True, validate=validate.Length(min=8))
    confirm_password = fields.Str(required=True, validate=validate.Length(min=8))
    
    @validates('new_password')
    def validate_password_strength(self, value):
        """Validate password meets strength requirements"""
        if not re.search(r'[A-Z]', value):
            raise ValidationError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', value):
            raise ValidationError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', value):
            raise ValidationError('Password must contain at least one number')


class NotificationPreferencesSchema(Schema):
    """Schema for notification preferences"""
    expense_added = fields.Bool()
    approval_needed = fields.Bool()
    settlement_due = fields.Bool()
    password_changed = fields.Bool()


class HouseholdSchema(Schema):
    id = fields.Str(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    created_by = fields.Str(dump_only=True)
    invite_code = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)

class ExpenseApprovalSchema(Schema):
    id = fields.Str(dump_only=True)
    expense_id = fields.Str(dump_only=True)
    user_id = fields.Str(dump_only=True)
    user_name = fields.Method("get_user_name")
    status = fields.Str(dump_only=True)
    approved = fields.Method("get_approved_status")
    reason = fields.Str()
    approved_at = fields.DateTime(dump_only=True)
    
    def get_user_name(self, obj):
        # Use cached user data if available from eager loading
        if hasattr(obj, '_user_cache'):
            return obj._user_cache.get(obj.user_id, "Unknown")
        
        # Fallback to direct query (slower)
        from app.models import User
        user = User.query.get(obj.user_id)
        return user.name if user else "Unknown"
    
    def get_approved_status(self, obj):
        return obj.status == 'approved'

class DeletionApprovalSchema(Schema):
    id = fields.Str(dump_only=True)
    expense_id = fields.Str(dump_only=True)
    user_id = fields.Str(dump_only=True)
    user_name = fields.Method("get_user_name")
    status = fields.Str(dump_only=True)
    approved = fields.Method("get_approved_status")
    approved_at = fields.DateTime(dump_only=True)
    
    def get_user_name(self, obj):
        # Use cached user data if available
        if hasattr(obj, '_user_cache'):
            return obj._user_cache.get(obj.user_id, "Unknown")
        
        # Fallback to direct query
        from app.models import User
        user = User.query.get(obj.user_id)
        return user.name if user else "Unknown"
    
    def get_approved_status(self, obj):
        return obj.status == 'approved'

class ExpenseSchema(Schema):
    id = fields.Str(dump_only=True)
    household_id = fields.Str(required=True)
    household_name = fields.Method("get_household_name")
    paid_by = fields.Str(required=True)
    payer_name = fields.Method("get_payer_name")
    amount = fields.Decimal(required=True, as_string=True, validate=validate.Range(min=0.01))
    expense_name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    description = fields.Str(allow_none=True, validate=validate.Length(max=250))
    category = fields.Str(allow_none=True, validate=validate.Length(max=100))
    date = fields.Date(required=True)
    receipt_url = fields.Str(allow_none=True, validate=validate.Length(max=500))
    status = fields.Str(dump_only=True)
    approvals = fields.Nested(ExpenseApprovalSchema, many=True, dump_only=True)
    deletion_approvals = fields.Nested(DeletionApprovalSchema, many=True, dump_only=True)
    deletion_requested_by = fields.Str(dump_only=True)
    deletion_requested_at = fields.DateTime(dump_only=True)
    deletion_reason = fields.Str(dump_only=True)
    edit_history = fields.Nested('ExpenseEditHistorySchema', many=True, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    def get_payer_name(self, obj):
        return obj.payer.name if obj.payer else "Unknown"
    
    def get_household_name(self, obj):
        return obj.household.name if obj.household else "Unknown"

class LineItemSchema(Schema):
    id = fields.Str(dump_only=True)
    household_id = fields.Str(dump_only=True)
    expense_name = fields.Str(required=True)
    category = fields.Str()
    usage_count = fields.Int(dump_only=True)
    last_used = fields.DateTime(dump_only=True)

class SettlementSchema(Schema):
    id = fields.Str(dump_only=True)
    household_id = fields.Str(required=True)
    from_user = fields.Str(required=True)
    from_user_name = fields.Method("get_from_user_name")
    to_user = fields.Str(required=True)
    to_user_name = fields.Method("get_to_user_name")
    amount = fields.Decimal(required=True, as_string=True)
    period_start = fields.Date(required=True)
    period_end = fields.Date(required=True)
    settled_at = fields.DateTime(dump_only=True)
    confirmed_by = fields.List(fields.Str())
    
    # Enhanced workflow fields
    status = fields.Str(dump_only=True)
    payment_method = fields.Str(allow_none=True)
    payment_reference = fields.Str(allow_none=True)
    proof_url = fields.Str(allow_none=True)
    notes = fields.Str(allow_none=True)
    confirmed_at = fields.DateTime(dump_only=True)
    completed_at = fields.DateTime(dump_only=True)
    cancelled_at = fields.DateTime(dump_only=True)
    cancelled_by = fields.Str(dump_only=True)
    cancellation_reason = fields.Str(dump_only=True)
    created_by = fields.Str(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    def get_from_user_name(self, obj):
        return obj.from_user_rel.name if obj.from_user_rel else "Unknown"
    
    def get_to_user_name(self, obj):
        return obj.to_user_rel.name if obj.to_user_rel else "Unknown"


class CreateSettlementSchema(Schema):
    """Schema for creating a new settlement"""
    household_id = fields.Str(required=True)
    from_user = fields.Str(required=True)
    to_user = fields.Str(required=True)
    amount = fields.Decimal(required=True, as_string=True, validate=validate.Range(min=0.01))
    period_start = fields.Date(required=True)
    period_end = fields.Date(required=True)
    payment_method = fields.Str(allow_none=True, validate=validate.OneOf([
        'cash', 'bank_transfer', 'mobile_money', 'venmo', 'paypal', 'other'
    ]))
    notes = fields.Str(allow_none=True, validate=validate.Length(max=1000))


class MarkPaidSchema(Schema):
    """Schema for marking settlement as paid"""
    payment_method = fields.Str(required=True, validate=validate.OneOf([
        'cash', 'bank_transfer', 'mobile_money', 'venmo', 'paypal', 'other'
    ]))
    payment_reference = fields.Str(allow_none=True, validate=validate.Length(max=255))
    proof_url = fields.Str(allow_none=True, validate=validate.Length(max=500))
    notes = fields.Str(allow_none=True, validate=validate.Length(max=1000))


class ConfirmReceiptSchema(Schema):
    """Schema for confirming receipt of payment"""
    notes = fields.Str(allow_none=True, validate=validate.Length(max=1000))


class CancelSettlementSchema(Schema):
    """Schema for cancelling a settlement"""
    reason = fields.Str(required=True, validate=validate.Length(min=1, max=1000))


class SettlementCommentSchema(Schema):
    """Schema for settlement comments"""
    id = fields.Str(dump_only=True)
    settlement_id = fields.Str(dump_only=True)
    user_id = fields.Str(dump_only=True)
    user_name = fields.Method("get_user_name")
    comment = fields.Str(required=True, validate=validate.Length(min=1, max=2000))
    created_at = fields.DateTime(dump_only=True)
    
    def get_user_name(self, obj):
        return obj.user.name if obj.user else "Unknown"


class AddCommentSchema(Schema):
    """Schema for adding a comment"""
    comment = fields.Str(required=True, validate=validate.Length(min=1, max=2000))

class ExpenseEditHistorySchema(Schema):
    id = fields.Str(dump_only=True)
    expense_id = fields.Str(dump_only=True)
    edited_by = fields.Str(dump_only=True)
    editor_name = fields.Method("get_editor_name")
    edited_at = fields.DateTime(dump_only=True)
    field_name = fields.Str(dump_only=True)
    old_value = fields.Str(dump_only=True)
    new_value = fields.Str(dump_only=True)
    change_reason = fields.Str(dump_only=True)
    
    def get_editor_name(self, obj):
        return obj.editor.name if obj.editor else "Unknown"

class ExpenseDeletionHistorySchema(Schema):
    id = fields.Str(dump_only=True)
    expense_id = fields.Str(dump_only=True)
    household_id = fields.Str(dump_only=True)
    household_name = fields.Method("get_household_name")
    paid_by = fields.Str(dump_only=True)
    payer_name = fields.Method("get_payer_name")
    amount = fields.Decimal(dump_only=True, as_string=True)
    expense_name = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True)
    category = fields.Str(dump_only=True)
    date = fields.Date(dump_only=True)
    deleted_by = fields.Str(dump_only=True)
    deleter_name = fields.Method("get_deleter_name")
    deleted_at = fields.DateTime(dump_only=True)
    deletion_reason = fields.Str(dump_only=True)
    original_created_at = fields.DateTime(dump_only=True)
    
    def get_payer_name(self, obj):
        return obj.payer.name if obj.payer else "Unknown"
    
    def get_household_name(self, obj):
        return obj.household.name if obj.household else "Unknown"
    
    def get_deleter_name(self, obj):
        return obj.deleter.name if obj.deleter else "Unknown"
