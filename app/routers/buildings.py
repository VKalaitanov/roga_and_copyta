from typing import List
from fastapi import Depends
from sqlalchemy.orm import Session

from app import models, schemas, crud
from app.database import get_db
from app.utils import SecureAPIRouter

router = SecureAPIRouter(prefix="/buildings", tags=["Buildings"])


@router.get(
    "/",
    response_model=List[schemas.Building],
    summary="Список всех зданий",
    description="Возвращает список всех зданий с адресами и координатами."
)
def get_buildings(db: Session = Depends(get_db)):
    """Получение списка всех зданий."""
    buildings = db.query(models.Building).all()

    # Добавляем дерево активностей для организаций внутри зданий
    for building in buildings:
        for org in building.organizations:
            crud.attach_children_to_activities(db, org.activities, max_depth=3)

    return buildings
