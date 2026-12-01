from typing import Protocol


class CatalogWriter(Protocol):
    """Persistence operations needed to seed a catalog without overwriting rows."""

    def ensure_store(self, code: str, name_en: str, name_ar: str) -> int: ...
    def ensure_aisle(self, store_id: int, code: str, name_en: str, name_ar: str) -> int: ...
    def ensure_shelf(self, store_id: int, aisle_id: int, code: str) -> int: ...
    def ensure_product(self, store_id: int, sku: str, name_en: str, name_ar: str) -> int: ...
    def ensure_location(
        self, store_id: int, product_id: int, shelf_id: int, stock_quantity: int
    ) -> None: ...


def seed_catalog(catalog: CatalogWriter) -> None:
    store_id = catalog.ensure_store("demo", "Demo Store", "المتجر التجريبي")
    pantry_id = catalog.ensure_aisle(store_id, "07", "Rice & Spices", "الأرز والتوابل")
    baking_id = catalog.ensure_aisle(store_id, "09", "Baking", "مستلزمات الخَبز")
    pantry_shelf = catalog.ensure_shelf(store_id, pantry_id, "A")
    baking_shelf = catalog.ensure_shelf(store_id, baking_id, "B")

    for sku, name_en, name_ar, shelf_id, quantity in (
        ("DEMO-RICE", "Basmati Rice", "أرز بسمتي", pantry_shelf, 24),
        ("DEMO-CUMIN", "Ground Cumin", "كمون مطحون", pantry_shelf, 15),
        ("DEMO-FLOUR", "All-Purpose Flour", "دقيق متعدد الاستخدامات", baking_shelf, 18),
        ("DEMO-BAKING-POWDER", "Baking Powder", "بيكنج باودر", baking_shelf, 0),
    ):
        product_id = catalog.ensure_product(store_id, sku, name_en, name_ar)
        catalog.ensure_location(store_id, product_id, shelf_id, quantity)
