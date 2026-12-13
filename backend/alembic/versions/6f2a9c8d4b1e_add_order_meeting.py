"""add order meeting info

Revision ID: 6f2a9c8d4b1e
Revises: 00d104c3b30f
Create Date: 2026-12-13 15:20:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6f2a9c8d4b1e"
down_revision: Union[str, None] = "00d104c3b30f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "orders",
        sa.Column(
            "meeting_time", sa.DateTime(), nullable=True, comment="约定见面时间"
        ),
    )
    op.add_column(
        "orders",
        sa.Column(
            "meeting_place",
            sa.String(length=255),
            nullable=True,
            comment="约定见面地点",
        ),
    )
    op.add_column(
        "orders",
        sa.Column(
            "contact_note",
            sa.String(length=255),
            nullable=True,
            comment="约见备注",
        ),
    )


def downgrade() -> None:
    op.drop_column("orders", "contact_note")
    op.drop_column("orders", "meeting_place")
    op.drop_column("orders", "meeting_time")
