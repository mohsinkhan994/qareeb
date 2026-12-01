from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request

from app.repositories.product_finder import ProductFinderRepository
from app.schemas.product_finder import ProductMatch, ShopperContext
from app.services.product_finder import ProductFinder, StoreNotFound


router = APIRouter(prefix="/stores/{store}", tags=["product finder"])

# URL parameters are sent to PostgreSQL as text, which cannot contain NUL bytes.
StoreReference = Annotated[str, Path(min_length=1, max_length=32, pattern=r"^[^\x00]+$")]
AisleCode = Annotated[str | None, Query(min_length=1, max_length=32, pattern=r"^[^\x00]+$")]
SearchQuery = Annotated[str, Query(min_length=1, max_length=80, pattern=r"^[^\x00]+$")]


def get_product_finder(request: Request) -> Iterator[ProductFinder]:
    with request.app.state.engine.connect() as connection:
        yield ProductFinder(ProductFinderRepository(connection))


Finder = Annotated[ProductFinder, Depends(get_product_finder)]


@router.get("/context")
def get_context(store: StoreReference, finder: Finder, aisle: AisleCode = None) -> ShopperContext:
    try:
        return finder.get_context(store, aisle)
    except StoreNotFound:
        raise HTTPException(status_code=404, detail="Store not found") from None


@router.get("/products/search")
def search_products(
    store: StoreReference, q: SearchQuery, finder: Finder, aisle: AisleCode = None
) -> list[ProductMatch]:
    query = q.strip()
    if not query:
        raise HTTPException(status_code=422, detail="Enter a product name")
    try:
        return finder.search(store, query, aisle)
    except StoreNotFound:
        raise HTTPException(status_code=404, detail="Store not found") from None
