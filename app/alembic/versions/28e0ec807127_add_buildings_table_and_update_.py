"""Add buildings table and update households with building_id

Revision ID: 28e0ec807127
Revises: 
Create Date: 2025-10-13 22:01:59.891741

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes


# revision identifiers, used by Alembic.
revision = '28e0ec807127'
down_revision = None
branch_labels = None
depends_on = None


"""Add buildings table and update households with building_id

Revision ID: 28e0ec807127
Revises: 
Create Date: 2025-10-13 22:01:59.891741

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes


# revision identifiers, used by Alembic.
revision = '28e0ec807127'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Drop all existing tables to start fresh
    op.drop_table('notification_target')
    op.drop_table('notice')
    op.drop_table('feedback_attachment')
    op.drop_table('feedback')
    op.drop_table('feedback_status')
    op.drop_table('feedback_category')
    op.drop_table('households')
    op.drop_table('users')
    op.drop_table('audit_log')
    
    # Create buildings table
    op.create_table('buildings',
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('address', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('total_floors', sa.Integer(), nullable=False),
        sa.Column('total_units_per_floor', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('floor_plan_config', sa.String(length=10000), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('building_id')
    )
    
    # Create users table
    op.create_table('users',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=64), nullable=False),
        sa.Column('email', sa.String(length=128), nullable=False),
        sa.Column('hashed_password', sa.String(length=128), nullable=False),
        sa.Column('full_name', sa.String(length=128), nullable=True),
        sa.Column('phone', sa.String(length=32), nullable=True),
        sa.Column('role', sa.Enum('ADMIN', 'RESIDENT', name='userrole'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('household_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('user_id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )
    
    # Create households table with building_id
    op.create_table('households',
        sa.Column('household_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=32), nullable=False),
        sa.Column('building', sa.String(length=8), nullable=False),
        sa.Column('floor', sa.Integer(), nullable=False),
        sa.Column('unit', sa.String(length=8), nullable=False),
        sa.Column('head_name', sa.String(length=128), nullable=False),
        sa.Column('phone', sa.String(length=32), nullable=False),
        sa.Column('cccd', sa.String(length=32), nullable=True),
        sa.Column('status', sa.Enum('ACTIVE', 'VACANT', name='householdstatus'), nullable=False),
        sa.Column('note', sa.String(), nullable=True),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['building_id'], ['buildings.building_id'], ),
        sa.PrimaryKeyConstraint('household_id'),
        sa.UniqueConstraint('code')
    )
    
    # Create feedback_category table
    op.create_table('feedback_category',
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint('category_id'),
        sa.UniqueConstraint('name')
    )
    
    # Create feedback_status table
    op.create_table('feedback_status',
        sa.Column('status_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint('status_id'),
        sa.UniqueConstraint('name')
    )
    
    # Create feedback table
    op.create_table('feedback',
        sa.Column('feedback_id', sa.Integer(), nullable=False),
        sa.Column('household_id', sa.Integer(), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('status_id', sa.Integer(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assigned_admin_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('priority', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='prioritylevel'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assigned_admin_id'], ['users.user_id'], ),
        sa.ForeignKeyConstraint(['category_id'], ['feedback_category.category_id'], ),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.user_id'], ),
        sa.ForeignKeyConstraint(['household_id'], ['households.household_id'], ),
        sa.ForeignKeyConstraint(['status_id'], ['feedback_status.status_id'], ),
        sa.PrimaryKeyConstraint('feedback_id')
    )
    
    # Create feedback_attachment table
    op.create_table('feedback_attachment',
        sa.Column('attachment_id', sa.Integer(), nullable=False),
        sa.Column('feedback_id', sa.Integer(), nullable=False),
        sa.Column('url', sa.String(length=512), nullable=False),
        sa.Column('mime', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['feedback_id'], ['feedback.feedback_id'], ),
        sa.PrimaryKeyConstraint('attachment_id')
    )
    
    # Create notice table
    op.create_table('notice',
        sa.Column('notice_id', sa.Integer(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('notice_id')
    )
    
    # Create notification_target table
    op.create_table('notification_target',
        sa.Column('notice_id', sa.Integer(), nullable=False),
        sa.Column('household_id', sa.Integer(), nullable=False),
        sa.Column('delivered_at', sa.DateTime(), nullable=True),
        sa.Column('read_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['household_id'], ['households.household_id'], ),
        sa.ForeignKeyConstraint(['notice_id'], ['notice.notice_id'], ),
        sa.PrimaryKeyConstraint('notice_id', 'household_id')
    )
    
    # Create audit_log table
    op.create_table('audit_log',
        sa.Column('audit_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('resource_type', sa.String(length=100), nullable=False),
        sa.Column('resource_id', sa.String(length=100), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('audit_id')
    )
    
    # Add foreign key constraint for users.household_id
    op.create_foreign_key('fk_users_household_id', 'users', 'households', ['household_id'], ['household_id'])


def downgrade():
    # Drop all tables
    op.drop_table('audit_log')
    op.drop_table('notification_target')
    op.drop_table('notice')
    op.drop_table('feedback_attachment')
    op.drop_table('feedback')
    op.drop_table('feedback_status')
    op.drop_table('feedback_category')
    op.drop_table('households')
    op.drop_table('users')
    op.drop_table('buildings')
