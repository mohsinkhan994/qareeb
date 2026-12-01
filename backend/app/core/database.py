import os

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def database_url() -> str:
    return os.environ["DATABASE_URL"]


def create_database_engine() -> Engine:
    return create_engine(database_url(), pool_pre_ping=True)


def is_database_ready(engine: Engine) -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False

    return True
