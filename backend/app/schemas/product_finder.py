from pydantic import BaseModel


class StoreSummary(BaseModel):
    id: int
    code: str
    name_en: str
    name_ar: str


class AisleSummary(BaseModel):
    code: str
    name_en: str
    name_ar: str


class ShopperContext(BaseModel):
    store: StoreSummary
    aisle: AisleSummary | None


class ShelfLocation(BaseModel):
    aisle_code: str
    aisle_name_en: str
    aisle_name_ar: str
    shelf_code: str


class ProductMatch(BaseModel):
    id: int
    name_en: str
    name_ar: str
    locations: list[ShelfLocation]
