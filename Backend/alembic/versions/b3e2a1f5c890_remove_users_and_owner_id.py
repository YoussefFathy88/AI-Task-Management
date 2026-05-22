"""remove users table and owner_id from tasks

Revision ID: b3e2a1f5c890
Revises: 7c6f1b2d9a10
Create Date: 2026-05-22 00:00:00.000000

Auth has been removed — tasks are no longer scoped to an owner.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b3e2a1f5c890"
down_revision: Union[str, Sequence[str], None] = "7c6f1b2d9a10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop the foreign-key reference before removing the column and table.
    op.drop_constraint("fk_tasks_owner_id_users", "tasks", type_="foreignkey")
    op.drop_index(op.f("ix_tasks_owner_id"), table_name="tasks")
    op.drop_column("tasks", "owner_id")

    op.drop_table("users")


def downgrade() -> None:
    # Re-create the users table with the minimal shape that existed before.
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )

    op.add_column("tasks", sa.Column("owner_id", sa.Integer(), nullable=True))
    op.create_index(op.f("ix_tasks_owner_id"), "tasks", ["owner_id"], unique=False)
    op.create_foreign_key(
        "fk_tasks_owner_id_users",
        "tasks",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="CASCADE",
    )
