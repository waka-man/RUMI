"""add user profile fields

Revision ID: f1a2b3c4d5e6
Revises: 5759b2e3e48c
Create Date: 2025-10-24 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'f1a2b3c4d5e6'
down_revision = '5759b2e3e48c'
branch_labels = None
depends_on = None


def upgrade():
    # Add new user profile fields
    op.add_column('users', sa.Column('username', sa.String(length=50), nullable=True))
    op.add_column('users', sa.Column('email_verified', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('users', sa.Column('email_verification_token', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('email_verification_expires', sa.DateTime(), nullable=True))
    op.add_column('users', sa.Column('password_reset_token', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('password_reset_expires', sa.DateTime(), nullable=True))
    op.add_column('users', sa.Column('last_password_change', sa.DateTime(), nullable=True))
    op.add_column('users', sa.Column('notification_preferences', postgresql.JSON(astext_type=sa.Text()), nullable=True))
    op.add_column('users', sa.Column('profile_completed', sa.Boolean(), nullable=False, server_default='false'))
    
    # Create unique constraint on username
    op.create_unique_constraint('uq_users_username', 'users', ['username'])
    
    # Backfill existing users with default values
    # Note: This will be done after adding columns
    # Set email_verified=True for existing users (grandfather clause)
    # Set profile_completed=True for existing users
    op.execute("UPDATE users SET email_verified = true WHERE email_verified = false")
    op.execute("UPDATE users SET profile_completed = true WHERE profile_completed = false")
    
    # Set default notification preferences for existing users
    op.execute("""
        UPDATE users 
        SET notification_preferences = '{"expense_added": true, "approval_needed": true, "settlement_due": true, "password_changed": true}'::json
        WHERE notification_preferences IS NULL
    """)


def downgrade():
    # Drop unique constraint
    op.drop_constraint('uq_users_username', 'users', type_='unique')
    
    # Remove all new columns
    op.drop_column('users', 'profile_completed')
    op.drop_column('users', 'notification_preferences')
    op.drop_column('users', 'last_password_change')
    op.drop_column('users', 'password_reset_expires')
    op.drop_column('users', 'password_reset_token')
    op.drop_column('users', 'email_verification_expires')
    op.drop_column('users', 'email_verification_token')
    op.drop_column('users', 'email_verified')
    op.drop_column('users', 'username')
