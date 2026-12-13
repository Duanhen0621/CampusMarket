"""add item contact info

Revision ID: 9c1d7e5a4f20
Revises: 6f2a9c8d4b1e
Create Date: 2026-12-13 16:10:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9c1d7e5a4f20"
down_revision: Union[str, None] = "6f2a9c8d4b1e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "items",
        sa.Column(
            "contact_info",
            sa.String(length=200),
            nullable=True,
            comment="卖家联系方式（手机号/微信/QQ/邮箱，发布必填）",
        ),
    )


def downgrade() -> None:
    op.drop_column("items", "contact_info")
