"""add_ticket_tags

Revision ID: 002_add_ticket_tags
Revises: 001_initial_schema
Create Date: 2026-06-28 17:35:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '002_add_ticket_tags'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column('tickets', sa.Column('tags', sa.String(length=255), nullable=True, server_default=""))

def downgrade() -> None:
    op.drop_column('tickets', 'tags')
