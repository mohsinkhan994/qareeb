import sqlalchemy as sa

from app.models.base import metadata


stores = sa.Table(
    "stores",
    metadata,
    sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
    sa.Column("code", sa.String(32), nullable=False),
    sa.Column("name_en", sa.Text, nullable=False),
    sa.Column("name_ar", sa.Text, nullable=False),
    sa.UniqueConstraint("code", name="uq_stores_code"),
)

aisles = sa.Table(
    "aisles",
    metadata,
    sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
    sa.Column("store_id", sa.Integer, sa.ForeignKey("stores.id"), nullable=False),
    sa.Column("code", sa.String(32), nullable=False),
    sa.Column("name_en", sa.Text, nullable=False),
    sa.Column("name_ar", sa.Text, nullable=False),
    sa.UniqueConstraint("store_id", "id", name="uq_aisles_store_id_id"),
    sa.UniqueConstraint("store_id", "code", name="uq_aisles_store_id_code"),
)

shelves = sa.Table(
    "shelves",
    metadata,
    sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
    sa.Column("store_id", sa.Integer, nullable=False),
    sa.Column("aisle_id", sa.Integer, nullable=False),
    sa.Column("code", sa.String(32), nullable=False),
    sa.ForeignKeyConstraint(["store_id", "aisle_id"], ["aisles.store_id", "aisles.id"]),
    sa.UniqueConstraint("store_id", "id", name="uq_shelves_store_id_id"),
    sa.UniqueConstraint("store_id", "aisle_id", "code", name="uq_shelves_store_aisle_code"),
)
