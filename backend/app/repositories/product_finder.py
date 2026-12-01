import re
from collections.abc import Sequence

import sqlalchemy as sa

from app.models import aisles, product_locations, products, shelves, stores


_ARABIC_MARKS = "[\u0640\u064b-\u065f\u0670]"
_ARABIC_VARIANTS = "أإآٱىة"
_ARABIC_NORMALIZED = "اااايه"
_ARABIC_TRANSLATION = str.maketrans(_ARABIC_VARIANTS, _ARABIC_NORMALIZED)
_RESULT_LIMIT = 30


class ProductFinderRepository:
    def __init__(self, connection: sa.Connection) -> None:
        self._connection = connection

    def find_store(self, reference: str) -> sa.RowMapping | None:
        code_match = stores.c.code == reference
        statement = (
            sa.select(stores)
            .where(sa.or_(code_match, sa.cast(stores.c.id, sa.String) == reference))
            .order_by(code_match.desc())
            .limit(1)
        )
        return self._connection.execute(statement).mappings().one_or_none()

    def find_aisle(self, store_id: int, code: str) -> sa.RowMapping | None:
        statement = sa.select(aisles.c.code, aisles.c.name_en, aisles.c.name_ar).where(
            aisles.c.store_id == store_id, aisles.c.code == code
        )
        return self._connection.execute(statement).mappings().one_or_none()

    def search(
        self, store_id: int, query: str, aisle_code: str | None
    ) -> Sequence[sa.RowMapping]:
        arabic_query = re.sub(_ARABIC_MARKS, "", query.translate(_ARABIC_TRANSLATION))
        if not arabic_query.strip():
            return []

        arabic_name = sa.func.regexp_replace(
            sa.func.translate(products.c.name_ar, _ARABIC_VARIANTS, _ARABIC_NORMALIZED),
            _ARABIC_MARKS,
            "",
            "g",
        )
        is_nearby = aisles.c.code == aisle_code if aisle_code is not None else sa.false()
        stocked = (
            sa.select(
                product_locations.c.product_id,
                aisles.c.code.label("aisle_code"),
                aisles.c.name_en.label("aisle_name_en"),
                aisles.c.name_ar.label("aisle_name_ar"),
                shelves.c.code.label("shelf_code"),
                is_nearby.label("nearby"),
            )
            .select_from(product_locations.join(shelves).join(aisles))
            .where(
                product_locations.c.store_id == store_id,
                product_locations.c.stock_quantity > 0,
            )
            .cte("stocked_locations")
        )
        availability = (
            sa.select(stocked.c.product_id, sa.func.bool_or(stocked.c.nearby).label("nearby"))
            .group_by(stocked.c.product_id)
            .subquery()
        )
        matching = (
            sa.select(products.c.id, products.c.name_en, products.c.name_ar, availability.c.nearby)
            .join(availability, products.c.id == availability.c.product_id)
            .where(
                products.c.store_id == store_id,
                products.c.is_active.is_(True),
                sa.or_(
                    products.c.name_en.icontains(query, autoescape=True),
                    arabic_name.contains(arabic_query, autoescape=True),
                ),
            )
            .order_by(availability.c.nearby.desc(), products.c.name_en, products.c.id)
            .limit(_RESULT_LIMIT)
            .cte("matching_products")
        )
        statement = (
            sa.select(
                matching.c.id,
                matching.c.name_en,
                matching.c.name_ar,
                stocked.c.aisle_code,
                stocked.c.aisle_name_en,
                stocked.c.aisle_name_ar,
                stocked.c.shelf_code,
            )
            .join(stocked, matching.c.id == stocked.c.product_id)
            .order_by(
                matching.c.nearby.desc(),
                matching.c.name_en,
                matching.c.id,
                stocked.c.nearby.desc(),
                stocked.c.aisle_code,
                stocked.c.shelf_code,
            )
        )
        return self._connection.execute(statement).mappings().all()
