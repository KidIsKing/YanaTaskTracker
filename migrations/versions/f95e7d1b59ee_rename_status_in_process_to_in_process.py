"""rename status IN PROCESS to IN_PROCESS

Revision ID: f95e7d1b59ee
Revises:
Create Date: 2026-12-13 21:56:20.269554

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f95e7d1b59ee'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Добавляем новое значение в ENUM
    op.execute("ALTER TYPE status ADD VALUE IF NOT EXISTS 'IN_PROCESS'")
    # Обновляем старые данные
    op.execute("UPDATE task SET status = 'IN_PROCESS' WHERE status::text = 'IN PROCESS'")


def downgrade() -> None:
    """Downgrade schema."""
    pass
