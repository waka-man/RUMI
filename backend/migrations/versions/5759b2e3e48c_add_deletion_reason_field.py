"""add deletion_reason field

Revision ID: 5759b2e3e48c
Revises: 83535442dd1e
Create Date: 2025-10-15 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5759b2e3e48c'
down_revision = '83535442dd1e'
branch_labels = None
depends_on = None


def upgrade():
    # Add deletion_reason column to expenses table
    op.add_column('expenses', sa.Column('deletion_reason', sa.String(length=250), nullable=True))


def downgrade():
    # Remove deletion_reason column from expenses table
    op.drop_column('expenses', 'deletion_reason')
