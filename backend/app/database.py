import os

from sqlalchemy import Engine, create_engine


def database_url() -> str:
    return os.environ["DATABASE_URL"]


def create_database_engine() -> Engine:
    return create_engine(database_url(), pool_pre_ping=True)
