"""add owner id to tasks

Revision ID: 7c6f1b2d9a10
Revises: 7392d4cb4818
Create Date: 2026-03-16 03:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7c6f1b2d9a10"
down_revision: Union[str, Sequence[str], None] = "7392d4cb4818"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("tasks", sa.Column("owner_id", sa.Integer(), nullable=True))
    op.execute(
        """
        UPDATE tasks
        SET owner_id = (
            SELECT id
            FROM users
            ORDER BY id
            LIMIT 1
        )
        """
    )
    op.alter_column("tasks", "owner_id", nullable=False)
    op.create_index(op.f("ix_tasks_owner_id"), "tasks", ["owner_id"], unique=False)
    op.create_foreign_key(
        "fk_tasks_owner_id_users",
        "tasks",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("fk_tasks_owner_id_users", "tasks", type_="foreignkey")
    op.drop_index(op.f("ix_tasks_owner_id"), table_name="tasks")
    op.drop_column("tasks", "owner_id")
