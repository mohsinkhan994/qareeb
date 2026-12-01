from sqlalchemy import Connection, Table, select
from sqlalchemy.dialects.postgresql import insert

from app.models import aisles, product_locations, products, shelves, stores


class CatalogRepository:
    """Persist catalog records using the caller's transaction."""

    def __init__(self, connection: Connection) -> None:
        self._connection = connection

    def ensure_store(self, code: str, name_en: str, name_ar: str) -> int:
        return self._insert_or_find_id(
            stores, {"code": code}, name_en=name_en, name_ar=name_ar
        )

    def ensure_aisle(self, store_id: int, code: str, name_en: str, name_ar: str) -> int:
        return self._insert_or_find_id(
            aisles,
            {"store_id": store_id, "code": code},
            name_en=name_en,
            name_ar=name_ar,
        )

    def ensure_shelf(self, store_id: int, aisle_id: int, code: str) -> int:
        return self._insert_or_find_id(
            shelves, {"store_id": store_id, "aisle_id": aisle_id, "code": code}
        )

    def ensure_product(self, store_id: int, sku: str, name_en: str, name_ar: str) -> int:
        return self._insert_or_find_id(
            products,
            {"store_id": store_id, "sku": sku},
            name_en=name_en,
            name_ar=name_ar,
        )

    def ensure_location(
        self, store_id: int, product_id: int, shelf_id: int, stock_quantity: int
    ) -> None:
        statement = (
            insert(product_locations)
            .values(
                store_id=store_id,
                product_id=product_id,
                shelf_id=shelf_id,
                stock_quantity=stock_quantity,
            )
            .on_conflict_do_nothing(
                index_elements=[
                    product_locations.c.store_id,
                    product_locations.c.product_id,
                    product_locations.c.shelf_id,
                ]
            )
        )
        self._connection.execute(statement)

    def _insert_or_find_id(
        self, table: Table, key: dict[str, int | str], **values: str
    ) -> int:
        statement = (
            insert(table)
            .values(**key, **values)
            .on_conflict_do_nothing(index_elements=list(key))
        )
        self._connection.execute(statement)
        return self._connection.execute(select(table.c.id).filter_by(**key)).scalar_one()
