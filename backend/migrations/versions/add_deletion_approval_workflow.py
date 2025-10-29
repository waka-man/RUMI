"""add deletion approval workflow

Revision ID: deletion_approval_001
Revises: d4d66fd88059
Create Date: 2025-10-15 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'deletion_approval_001'
down_revision = 'd4d66fd88059'
branch_labels = None
depends_on = None


def upgrade():
    # Add deletion-related columns to expenses table
    op.add_column('expenses', sa.Column('deletion_requested_by', sa.String(36), nullable=True))
    op.add_column('expenses', sa.Column('deletion_requested_at', sa.DateTime(), nullable=True))
    op.create_foreign_key('fk_expenses_deletion_requested_by', 'expenses', 'users', ['deletion_requested_by'], ['id'])
    
    # Create deletion_approvals table
    op.create_table(
        'deletion_approvals',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('expense_id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('status', sa.String(20), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['expense_id'], ['expenses.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    # Drop deletion_approvals table
    op.drop_table('deletion_approvals')
    
    # Remove deletion-related columns from expenses table
    op.drop_constraint('fk_expenses_deletion_requested_by', 'expenses', type_='foreignkey')
    op.drop_column('expenses', 'deletion_requested_at')
    op.drop_column('expenses', 'deletion_requested_by')
