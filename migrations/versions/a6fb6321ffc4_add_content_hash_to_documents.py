"""add content hash to documents

Revision ID: a6fb6321ffc4
Revises: bdef57051079
Create Date: 2026-12-23 20:49:19.825102

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a6fb6321ffc4'
down_revision: Union[str, Sequence[str], None] = 'bdef57051079'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TABLE documents ADD COLUMN content_hash text NOT NULL DEFAULT ''")
    op.execute("ALTER TABLE documents ALTER COLUMN content_hash DROP DEFAULT")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE documents DROP COLUMN content_hash")
