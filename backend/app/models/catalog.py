import sqlalchemy as sa

from app.models.base import metadata


products = sa.Table(
    "products",
    metadata,
    sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
    sa.Column("store_id", sa.Integer, sa.ForeignKey("stores.id"), nullable=False),
    sa.Column("sku", sa.String(64), nullable=False),
    sa.Column("name_en", sa.Text, nullable=False),
    sa.Column("name_ar", sa.Text, nullable=False),
    sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
    sa.UniqueConstraint("store_id", "id", name="uq_products_store_id_id"),
    sa.UniqueConstraint("store_id", "sku", name="uq_products_store_id_sku"),
)

product_locations = sa.Table(
    "product_locations",
    metadata,
    sa.Column("store_id", sa.Integer, primary_key=True),
    sa.Column("product_id", sa.Integer, primary_key=True),
    sa.Column("shelf_id", sa.Integer, primary_key=True),
    sa.Column("stock_quantity", sa.Integer, nullable=False, server_default="0"),
    sa.ForeignKeyConstraint(
        ["store_id", "product_id"], ["products.store_id", "products.id"]
    ),
    sa.ForeignKeyConstraint(
        ["store_id", "shelf_id"], ["shelves.store_id", "shelves.id"]
    ),
    sa.CheckConstraint("stock_quantity >= 0", name="ck_product_locations_stock"),
    sa.Index("ix_product_locations_store_shelf", "store_id", "shelf_id"),
)
