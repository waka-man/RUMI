"""enhance settlement workflow

Revision ID: g7h8i9j0k1l2
Revises: f1a2b3c4d5e6
Create Date: 2025-10-28 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'g7h8i9j0k1l2'
down_revision = 'f1a2b3c4d5e6'
branch_labels = None
depends_on = None


def upgrade():
    # Add new fields to settlements table
    op.add_column('settlements', sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'))
    op.add_column('settlements', sa.Column('payment_method', sa.String(length=50), nullable=True))
    op.add_column('settlements', sa.Column('payment_reference', sa.String(length=255), nullable=True))
    op.add_column('settlements', sa.Column('proof_url', sa.String(length=500), nullable=True))
    op.add_column('settlements', sa.Column('notes', sa.Text(), nullable=True))
    op.add_column('settlements', sa.Column('confirmed_at', sa.DateTime(), nullable=True))
    op.add_column('settlements', sa.Column('completed_at', sa.DateTime(), nullable=True))
    op.add_column('settlements', sa.Column('cancelled_at', sa.DateTime(), nullable=True))
    op.add_column('settlements', sa.Column('cancelled_by', sa.String(length=36), nullable=True))
    op.add_column('settlements', sa.Column('cancellation_reason', sa.Text(), nullable=True))
    op.add_column('settlements', sa.Column('created_by', sa.String(length=36), nullable=True))
    op.add_column('settlements', sa.Column('updated_at', sa.DateTime(), nullable=True))
    
    # Add foreign key constraints
    op.create_foreign_key('fk_settlements_cancelled_by', 'settlements', 'users', ['cancelled_by'], ['id'])
    op.create_foreign_key('fk_settlements_created_by', 'settlements', 'users', ['created_by'], ['id'])
    
    # Create settlement_comments table
    op.create_table(
        'settlement_comments',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('settlement_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('comment', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['settlement_id'], ['settlements.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    # Create indexes for better query performance
    op.create_index('ix_settlements_status', 'settlements', ['status'])
    op.create_index('ix_settlements_household_id_status', 'settlements', ['household_id', 'status'])
    op.create_index('ix_settlement_comments_settlement_id', 'settlement_comments', ['settlement_id'])
    
    # Backfill existing settlements with default status
    op.execute("UPDATE settlements SET status = 'completed' WHERE status IS NULL")
    op.execute("UPDATE settlements SET updated_at = settled_at WHERE updated_at IS NULL")


def downgrade():
    # Drop indexes
    op.drop_index('ix_settlement_comments_settlement_id', table_name='settlement_comments')
    op.drop_index('ix_settlements_household_id_status', table_name='settlements')
    op.drop_index('ix_settlements_status', table_name='settlements')
    
    # Drop settlement_comments table
    op.drop_table('settlement_comments')
    
    # Drop foreign key constraints
    op.drop_constraint('fk_settlements_created_by', 'settlements', type_='foreignkey')
    op.drop_constraint('fk_settlements_cancelled_by', 'settlements', type_='foreignkey')
    
    # Remove new columns from settlements table
    op.drop_column('settlements', 'updated_at')
    op.drop_column('settlements', 'created_by')
    op.drop_column('settlements', 'cancellation_reason')
    op.drop_column('settlements', 'cancelled_by')
    op.drop_column('settlements', 'cancelled_at')
    op.drop_column('settlements', 'completed_at')
    op.drop_column('settlements', 'confirmed_at')
    op.drop_column('settlements', 'notes')
    op.drop_column('settlements', 'proof_url')
    op.drop_column('settlements', 'payment_reference')
    op.drop_column('settlements', 'payment_method')
    op.drop_column('settlements', 'status')
