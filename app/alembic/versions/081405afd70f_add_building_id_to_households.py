"""add_building_id_to_households

Revision ID: 081405afd70f
Revises: 28e0ec807127
Create Date: 2025-10-14 21:21:39.112876

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '081405afd70f'
down_revision = '28e0ec807127'
branch_labels = None
depends_on = None


def upgrade():
    # Add building_id column to households table
    op.add_column('households', sa.Column('building_id', sa.Integer(), nullable=True))
    
    # Create a default building if it doesn't exist
    op.execute("""
        INSERT INTO buildings (building_id, name, address, description, total_floors, total_units_per_floor, is_active, created_at, updated_at)
        VALUES (1, 'Default Building', 'Default Address', 'Default building for existing households', 10, 4, true, NOW(), NOW())
        ON CONFLICT (building_id) DO NOTHING
    """)
    
    # Update all existing households to reference the default building
    op.execute("UPDATE households SET building_id = 1 WHERE building_id IS NULL")
    
    # Make building_id NOT NULL after setting default values
    op.alter_column('households', 'building_id', nullable=False)
    
    # Add foreign key constraint
    op.create_foreign_key('fk_households_building_id', 'households', 'buildings', ['building_id'], ['building_id'])


def downgrade():
    # Remove foreign key constraint
    op.drop_constraint('fk_households_building_id', 'households', type_='foreignkey')
    
    # Remove building_id column
    op.drop_column('households', 'building_id')
