"""initial schema

Revision ID: b643aa5c8585
Revises: 
Create Date: 2026-08-24 17:10:19.891927

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from topmovie.infra.database import Base


# revision identifiers, used by Alembic.
revision: str = 'b643aa5c8585'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 初始基线：按当前 ORM 模型创建全部表，已存在的表不会重复创建
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    """Downgrade schema."""
    Base.metadata.drop_all(bind=op.get_bind())
