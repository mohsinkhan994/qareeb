from sqlalchemy import Connection, Table, select
from sqlalchemy.dialects.postgresql import insert

from app.catalog import aisles, product_locations, products, shelves, stores
from app.database import create_database_engine


def insert_or_find_id(
    connection: Connection,
    table: Table,
    key: dict[str, int | str],
    **values: str,
) -> int:
    statement = insert(table).values(**key, **values).on_conflict_do_nothing(
        index_elements=list(key)
    )
    connection.execute(statement)
    return connection.execute(select(table.c.id).filter_by(**key)).scalar_one()


def seed_catalog(connection: Connection) -> None:
    store_id = insert_or_find_id(
        connection, stores, {"code": "demo"}, name_en="Demo Store", name_ar="المتجر التجريبي"
    )
    pantry_id = insert_or_find_id(
        connection, aisles, {"store_id": store_id, "code": "07"},
        name_en="Rice & Spices", name_ar="الأرز والتوابل",
    )
    baking_id = insert_or_find_id(
        connection, aisles, {"store_id": store_id, "code": "09"},
        name_en="Baking", name_ar="مستلزمات الخَبز",
    )
    pantry_shelf = insert_or_find_id(
        connection, shelves, {"store_id": store_id, "aisle_id": pantry_id, "code": "A"}
    )
    baking_shelf = insert_or_find_id(
        connection, shelves, {"store_id": store_id, "aisle_id": baking_id, "code": "B"}
    )

    for sku, name_en, name_ar, shelf_id, quantity in (
        ("DEMO-RICE", "Basmati Rice", "أرز بسمتي", pantry_shelf, 24),
        ("DEMO-CUMIN", "Ground Cumin", "كمون مطحون", pantry_shelf, 15),
        ("DEMO-FLOUR", "All-Purpose Flour", "دقيق متعدد الاستخدامات", baking_shelf, 18),
        ("DEMO-BAKING-POWDER", "Baking Powder", "بيكنج باودر", baking_shelf, 0),
    ):
        product_id = insert_or_find_id(
            connection, products, {"store_id": store_id, "sku": sku},
            name_en=name_en, name_ar=name_ar,
        )
        connection.execute(
            insert(product_locations)
            .values(
                store_id=store_id, product_id=product_id,
                shelf_id=shelf_id, stock_quantity=quantity,
            )
            .on_conflict_do_nothing()
        )


def main() -> None:
    engine = create_database_engine()
    try:
        with engine.begin() as connection:
            seed_catalog(connection)
    finally:
        engine.dispose()
    print("Demo catalog is ready.")


if __name__ == "__main__":
    main()
