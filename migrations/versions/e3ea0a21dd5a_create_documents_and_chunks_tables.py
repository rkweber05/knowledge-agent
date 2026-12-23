"""create documents and chunks tables

Revision ID: e3ea0a21dd5a
Revises: b7609aa23ce4
Create Date: 2026-12-23 01:01:31.902326

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e3ea0a21dd5a'
down_revision: Union[str, Sequence[str], None] = 'b7609aa23ce4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        """
        CREATE TABLE documents (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source_path text NOT NULL UNIQUE,
            url text NOT NULL,
            title text NOT NULL,
            section text NOT NULL,
            source_commit text NOT NULL,
            ingested_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE chunks (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            document_id bigint NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
            position integer NOT NULL,
            heading_path text NOT NULL,
            content text NOT NULL,
            embedding vector(1024) NOT NULL,
            UNIQUE (document_id, position)
        )
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TABLE chunks")
    op.execute("DROP TABLE documents")
