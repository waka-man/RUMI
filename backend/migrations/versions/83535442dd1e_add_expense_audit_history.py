"""add_expense_audit_history

Revision ID: 83535442dd1e
Revises: deletion_approval_001
Create Date: 2025-10-15 17:18:36.147296

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '83535442dd1e'
down_revision = 'deletion_approval_001'
branch_labels = None
depends_on = None


def upgrade():
    # Create expense_edit_history table
    op.create_table(
        'expense_edit_history',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('expense_id', sa.String(36), sa.ForeignKey('expenses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('edited_by', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('edited_at', sa.DateTime, nullable=False),
        sa.Column('field_name', sa.String(100), nullable=False),
        sa.Column('old_value', sa.Text),
        sa.Column('new_value', sa.Text),
        sa.Column('change_reason', sa.Text)
    )
    
    # Create expense_deletion_history table
    op.create_table(
        'expense_deletion_history',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('expense_id', sa.String(36), nullable=False),  # Not FK since expense is deleted
        sa.Column('household_id', sa.String(36), sa.ForeignKey('households.id'), nullable=False),
        sa.Column('paid_by', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('expense_name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(250)),
        sa.Column('category', sa.String(100)),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('deleted_by', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('deleted_at', sa.DateTime, nullable=False),
        sa.Column('deletion_reason', sa.Text),
        sa.Column('original_created_at', sa.DateTime, nullable=False)
    )
    
    # Add indexes for better query performance
    op.create_index('idx_edit_history_expense', 'expense_edit_history', ['expense_id'])
    op.create_index('idx_edit_history_edited_by', 'expense_edit_history', ['edited_by'])
    op.create_index('idx_deletion_history_household', 'expense_deletion_history', ['household_id'])
    op.create_index('idx_deletion_history_deleted_by', 'expense_deletion_history', ['deleted_by'])


def downgrade():
    op.drop_index('idx_deletion_history_deleted_by', 'expense_deletion_history')
    op.drop_index('idx_deletion_history_household', 'expense_deletion_history')
    op.drop_index('idx_edit_history_edited_by', 'expense_edit_history')
    op.drop_index('idx_edit_history_expense', 'expense_edit_history')
    op.drop_table('expense_deletion_history')
    op.drop_table('expense_edit_history')
