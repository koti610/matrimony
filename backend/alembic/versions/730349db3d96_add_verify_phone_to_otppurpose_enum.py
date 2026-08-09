"""add verify_phone to otppurpose enum

Revision ID: 730349db3d96
Revises: 1175b7c95b68
Create Date: 2026-08-09 08:16:57.473674
"""
from alembic import op
import sqlalchemy as sa


revision = '730349db3d96'
down_revision = '1175b7c95b68'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Autogenerate doesn't detect changes to native Postgres enum types -
    # OTPPurpose.VERIFY_PHONE was added in Python (app/models/otp_models.py)
    # but the DB-side enum needs this explicit ALTER TYPE.
    op.execute("ALTER TYPE otppurpose ADD VALUE IF NOT EXISTS 'verify_phone'")


def downgrade() -> None:
    # Postgres has no DROP VALUE for enum types (would require recreating
    # the type and remapping every dependent column) - downgrading past
    # this point isn't supported.
    pass
