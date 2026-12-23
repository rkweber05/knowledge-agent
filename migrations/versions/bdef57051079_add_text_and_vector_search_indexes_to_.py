"""add text and vector search indexes to chunks

Revision ID: bdef57051079
Revises: e3ea0a21dd5a
Create Date: 2026-12-23 01:11:40.508090

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bdef57051079'
down_revision: Union[str, Sequence[str], None] = 'e3ea0a21dd5a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        ALTER TABLE chunks
        ADD COLUMN search_vector tsvector
        GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
        """
    )
    op.execute("CREATE INDEX chunks_search_vector_idx ON chunks USING gin (search_vector)")
    op.execute(
        "CREATE INDEX chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP INDEX chunks_embedding_idx")
    op.execute("DROP INDEX chunks_search_vector_idx")
    op.execute("ALTER TABLE chunks DROP COLUMN search_vector")
