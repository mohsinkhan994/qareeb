import unittest
from uuid import uuid4

from app.core.database import create_database_engine
from app.models import products
from app.repositories.catalog import CatalogRepository
from app.repositories.product_finder import ProductFinderRepository
from app.services.product_finder import ProductFinder, StoreNotFound


class ProductFinderTest(unittest.TestCase):
    def setUp(self):
        engine = create_database_engine()
        self.addCleanup(engine.dispose)
        connection = engine.connect()
        self.addCleanup(connection.close)
        transaction = connection.begin()
        self.addCleanup(transaction.rollback)

        writer = CatalogRepository(connection)
        self.store_code = f"finder-{uuid4().hex[:12]}"
        self.store_id = writer.ensure_store(self.store_code, "Test Store", "متجر تجريبي")
        near = writer.ensure_aisle(self.store_id, "07", "Pantry", "المؤن")
        far = writer.ensure_aisle(self.store_id, "09", "Offers", "عروض")
        near_shelf = writer.ensure_shelf(self.store_id, near, "A")
        far_shelf = writer.ensure_shelf(self.store_id, far, "B")

        self.near_product = writer.ensure_product(
            self.store_id, "NEAR", "Z Basmati Rice", "أَرُزّ بَسْمَتِي"
        )
        self.far_product = writer.ensure_product(self.store_id, "FAR", "A White Rice", "أرز أبيض")
        empty = writer.ensure_product(self.store_id, "EMPTY", "Rice Box", "علبة أرز")
        inactive = writer.ensure_product(self.store_id, "INACTIVE", "Rice Bag", "كيس أرز")
        writer.ensure_location(self.store_id, self.near_product, near_shelf, 5)
        writer.ensure_location(self.store_id, self.near_product, far_shelf, 3)
        writer.ensure_location(self.store_id, self.far_product, far_shelf, 6)
        writer.ensure_location(self.store_id, empty, near_shelf, 0)
        writer.ensure_location(self.store_id, inactive, near_shelf, 2)
        connection.execute(products.update().where(products.c.id == inactive).values(is_active=False))

        other_store = writer.ensure_store(f"{self.store_code}-b", "Other Store", "متجر آخر")
        other_aisle = writer.ensure_aisle(other_store, "07", "Pantry", "المؤن")
        other_shelf = writer.ensure_shelf(other_store, other_aisle, "A")
        other_product = writer.ensure_product(other_store, "OTHER", "Other Rice", "أرز آخر")
        writer.ensure_location(other_store, other_product, other_shelf, 9)

        self.finder = ProductFinder(ProductFinderRepository(connection))

    def test_ranks_nearby_products_and_groups_stocked_locations_in_the_same_store(self):
        results = self.finder.search(self.store_code, "rIcE", "07")
        self.assertEqual([self.near_product, self.far_product], [product.id for product in results])
        self.assertEqual(
            [("07", "A"), ("09", "B")],
            [(location.aisle_code, location.shelf_code) for location in results[0].locations],
        )

    def test_matches_arabic_variants_and_treats_wildcards_as_literals(self):
        results = self.finder.search(self.store_code, "ارُز بسمتي", None)
        self.assertEqual([self.near_product], [product.id for product in results])
        for query in ("%", "_"):
            with self.subTest(query=query):
                self.assertEqual([], self.finder.search(self.store_code, query, None))

    def test_resolves_store_id_and_ignores_unknown_aisle(self):
        context = self.finder.get_context(str(self.store_id), "07")
        self.assertEqual(self.store_code, context.store.code)
        self.assertEqual("07", context.aisle.code)
        self.assertIsNone(self.finder.get_context(self.store_code, "unknown").aisle)
        with self.assertRaises(StoreNotFound):
            self.finder.get_context(f"{self.store_code}-missing", "07")


if __name__ == "__main__":
    unittest.main()
