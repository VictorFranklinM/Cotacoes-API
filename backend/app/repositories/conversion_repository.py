from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Conversion


class ConversionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, conversion: Conversion) -> Conversion:
        self.db.add(conversion)
        self.db.commit()
        self.db.refresh(conversion)  # traz os valores como o banco gravou
        return conversion

    def list_by_user(self, user_id: int, offset: int, limit: int) -> list[Conversion]:
        query = (
            select(Conversion)
            .where(Conversion.user_id == user_id)
            .order_by(Conversion.id.desc())  # mais recentes primeiro
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(query))

    def count_by_user(self, user_id: int) -> int:
        query = select(func.count()).select_from(Conversion).where(Conversion.user_id == user_id)
        return self.db.scalar(query)
