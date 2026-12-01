from app.core.database import create_database_engine
from app.repositories.catalog import CatalogRepository
from app.services.catalog_seed import seed_catalog


def main() -> None:
    engine = create_database_engine()
    try:
        with engine.begin() as connection:
            seed_catalog(CatalogRepository(connection))
    finally:
        engine.dispose()
    print("Demo catalog is ready.")


if __name__ == "__main__":
    main()
