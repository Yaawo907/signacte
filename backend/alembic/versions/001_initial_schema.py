"""Schéma initial Signacte

Revision ID: 001
Revises:
Create Date: 2026-05-20 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"")

    op.execute("CREATE TYPE userrole AS ENUM ('huissier','greffier','partie','admin')")
    op.execute("CREATE TYPE actstatus AS ENUM ('brouillon','en_attente','signifie','refuse','expire')")
    op.execute("CREATE TYPE acttype AS ENUM ('commandement_payer','assignation','saisie','signification_jugement','mise_en_demeure','autre')")

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", sa.Enum("huissier", "greffier", "partie", "admin", name="userrole"), nullable=False),
        sa.Column("official_number", sa.String(100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("public_key_pem", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "acts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("reference", sa.String(100), nullable=False, unique=True),
        sa.Column("type", sa.Enum("commandement_payer", "assignation", "saisie", "signification_jugement", "mise_en_demeure", "autre", name="acttype"), nullable=False),
        sa.Column("status", sa.Enum("brouillon", "en_attente", "signifie", "refuse", "expire", name="actstatus"), nullable=False, server_default="brouillon"),
        sa.Column("subject", sa.String(500), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("huissier_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("partie_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("integrity_hash", sa.String(64), nullable=True),
        sa.Column("signified_at", sa.DateTime(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_acts_reference", "acts", ["reference"], unique=True)

    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("act_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("acts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("filename_original", sa.String(255), nullable=False),
        sa.Column("filename_stored", sa.String(255), nullable=False),
        sa.Column("content_type", sa.String(100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256_hash", sa.String(64), nullable=False),
        sa.Column("encryption_iv", sa.String(24), nullable=False),
        sa.Column("encryption_tag", sa.String(32), nullable=False),
        sa.Column("is_main", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("act_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("acts.id"), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("user_agent", sa.String(500), nullable=True),
        sa.Column("metadata", postgresql.JSON(), nullable=True),
        sa.Column("previous_hash", sa.String(64), nullable=True),
        sa.Column("entry_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "blockchain_anchors",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("act_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("acts.id"), nullable=False, unique=True),
        sa.Column("tx_hash", sa.String(66), nullable=False, unique=True),
        sa.Column("block_number", sa.BigInteger(), nullable=True),
        sa.Column("block_hash", sa.String(66), nullable=True),
        sa.Column("gas_used", sa.Integer(), nullable=True),
        sa.Column("act_hash", sa.String(64), nullable=False),
        sa.Column("confirmed", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("network_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("confirmed_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("blockchain_anchors")
    op.drop_table("audit_logs")
    op.drop_table("documents")
    op.drop_table("acts")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS acttype")
    op.execute("DROP TYPE IF EXISTS actstatus")
    op.execute("DROP TYPE IF EXISTS userrole")
