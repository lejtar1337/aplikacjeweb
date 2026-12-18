"""add project members

Revision ID: lab9_project_members
Revises: c78b36a18b37
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "lab9_project_members"
down_revision: Union[str, Sequence[str], None] = "c78b36a18b37"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "project_members",
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("project_id", "user_id"),
    )
    op.execute(
        """
        INSERT INTO project_members (project_id, user_id, role)
        SELECT projects.id, owner.id, 'owner'
        FROM projects, (SELECT min(id) AS id FROM users WHERE password_hash IS NOT NULL) AS owner
        WHERE owner.id IS NOT NULL
        """
    )


def downgrade() -> None:
    op.drop_table("project_members")
