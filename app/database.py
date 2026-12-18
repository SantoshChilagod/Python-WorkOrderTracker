from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings


if not settings.SQLSERVER_CONNECTION_STRING:
    raise RuntimeError(
        "SQLSERVER_CONNECTION_STRING is missing in .env"
    )


connection_string = quote_plus(
    settings.SQLSERVER_CONNECTION_STRING
)


DATABASE_URL = (
    f"mssql+pyodbc:///?odbc_connect={connection_string}"
)


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()