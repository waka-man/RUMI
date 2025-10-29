"""add created_at to settlements

Revision ID: 7736171b39b4
Revises: 17ca6b046541
Create Date: 2025-10-28 16:30:17.999167

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7736171b39b4'
down_revision = '17ca6b046541'
branch_labels = None
depends_on = None


def upgrade():
    # Add created_at column to settlements table
    op.add_column('settlements', sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')))


def downgrade():
    # Remove created_at column
    op.drop_column('settlements', 'created_at')
