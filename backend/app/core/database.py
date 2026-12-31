from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Classe mãe de todas as tabelas."""


def get_db() -> Iterator[Session]:
    """Abre uma sessão por requisição e a fecha no final."""
    with SessionLocal() as session:
        yield session
