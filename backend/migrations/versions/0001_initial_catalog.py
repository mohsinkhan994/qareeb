"""Create the store catalog and shelf locations."""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_catalog"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "stores",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("code", sa.String(32), nullable=False),
        sa.Column("name_en", sa.Text, nullable=False),
        sa.Column("name_ar", sa.Text, nullable=False),
        sa.UniqueConstraint("code", name="uq_stores_code"),
    )
    op.create_table(
        "aisles",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("store_id", sa.Integer, sa.ForeignKey("stores.id"), nullable=False),
        sa.Column("code", sa.String(32), nullable=False),
        sa.Column("name_en", sa.Text, nullable=False),
        sa.Column("name_ar", sa.Text, nullable=False),
        sa.UniqueConstraint("store_id", "id", name="uq_aisles_store_id_id"),
        sa.UniqueConstraint("store_id", "code", name="uq_aisles_store_id_code"),
    )
    op.create_table(
        "shelves",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("store_id", sa.Integer, nullable=False),
        sa.Column("aisle_id", sa.Integer, nullable=False),
        sa.Column("code", sa.String(32), nullable=False),
        sa.ForeignKeyConstraint(["store_id", "aisle_id"], ["aisles.store_id", "aisles.id"]),
        sa.UniqueConstraint("store_id", "id", name="uq_shelves_store_id_id"),
        sa.UniqueConstraint("store_id", "aisle_id", "code", name="uq_shelves_store_aisle_code"),
    )
    op.create_table(
        "products",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("store_id", sa.Integer, sa.ForeignKey("stores.id"), nullable=False),
        sa.Column("sku", sa.String(64), nullable=False),
        sa.Column("name_en", sa.Text, nullable=False),
        sa.Column("name_ar", sa.Text, nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("store_id", "id", name="uq_products_store_id_id"),
        sa.UniqueConstraint("store_id", "sku", name="uq_products_store_id_sku"),
    )
    op.create_table(
        "product_locations",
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
    )
    op.create_index(
        "ix_product_locations_store_shelf", "product_locations", ["store_id", "shelf_id"]
    )


def downgrade() -> None:
    op.drop_table("product_locations")
    op.drop_table("shelves")
    op.drop_table("products")
    op.drop_table("aisles")
    op.drop_table("stores")
