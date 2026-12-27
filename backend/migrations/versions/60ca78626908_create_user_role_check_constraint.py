"""create user role check constraint

Revision ID: 60ca78626908
Revises: 056800c0fdd4
Create Date: 2026-12-26 19:44:11.361276

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '60ca78626908'
down_revision: Union[str, Sequence[str], None] = '056800c0fdd4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_valid_user_role",
        "users",
        "role IN ('student', 'recruiter', 'placement_officer', 'admin')"
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_valid_user_role",
        "users",
        type_="check"
    )
