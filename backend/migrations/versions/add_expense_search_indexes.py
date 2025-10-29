"""Add indexes for expense search and filtering

Revision ID: e7f8g9h0i1j2
Revises: f1a2b3c4d5e6
Create Date: 2025-10-26

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e7f8g9h0i1j2'
down_revision = 'f1a2b3c4d5e6'
branch_labels = None
depends_on = None


def upgrade():
    # Add indexes to improve search and filtering performance
    op.create_index('idx_expenses_expense_name', 'expenses', ['expense_name'])
    op.create_index('idx_expenses_category', 'expenses', ['category'])
    op.create_index('idx_expenses_date', 'expenses', ['date'])
    op.create_index('idx_expenses_amount', 'expenses', ['amount'])
    op.create_index('idx_expenses_household_id', 'expenses', ['household_id'])
    op.create_index('idx_expenses_paid_by', 'expenses', ['paid_by'])
    op.create_index('idx_expenses_status', 'expenses', ['status'])


def downgrade():
    # Remove indexes
    op.drop_index('idx_expenses_status', table_name='expenses')
    op.drop_index('idx_expenses_paid_by', table_name='expenses')
    op.drop_index('idx_expenses_household_id', table_name='expenses')
    op.drop_index('idx_expenses_amount', table_name='expenses')
    op.drop_index('idx_expenses_date', table_name='expenses')
    op.drop_index('idx_expenses_category', table_name='expenses')
    op.drop_index('idx_expenses_expense_name', table_name='expenses')
