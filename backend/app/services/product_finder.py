from app.repositories.product_finder import ProductFinderRepository
from app.schemas.product_finder import (
    AisleSummary,
    ProductMatch,
    ShelfLocation,
    ShopperContext,
    StoreSummary,
)


class StoreNotFound(Exception):
    pass


class ProductFinder:
    def __init__(self, repository: ProductFinderRepository) -> None:
        self._repository = repository

    def _get_store(self, reference: str) -> StoreSummary:
        store = self._repository.find_store(reference)
        if store is None:
            raise StoreNotFound(reference)
        return StoreSummary.model_validate(store)

    def get_context(self, reference: str, aisle_code: str | None) -> ShopperContext:
        store = self._get_store(reference)
        aisle = self._repository.find_aisle(store.id, aisle_code) if aisle_code else None
        return ShopperContext(
            store=store,
            aisle=AisleSummary.model_validate(aisle) if aisle is not None else None,
        )

    def search(self, reference: str, query: str, aisle_code: str | None) -> list[ProductMatch]:
        store = self._get_store(reference)
        matches: dict[int, ProductMatch] = {}
        for row in self._repository.search(store.id, query, aisle_code):
            product_id = row["id"]
            if product_id not in matches:
                matches[product_id] = ProductMatch(
                    id=product_id,
                    name_en=row["name_en"],
                    name_ar=row["name_ar"],
                    locations=[],
                )
            matches[product_id].locations.append(ShelfLocation.model_validate(row))
        return list(matches.values())
