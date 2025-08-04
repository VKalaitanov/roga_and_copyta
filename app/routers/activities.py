from typing import List
from fastapi import Depends
from sqlalchemy.orm import Session

from app import schemas, crud
from app.database import get_db
from app.utils import SecureAPIRouter

router = SecureAPIRouter(prefix="/activities", tags=["Activities"])


@router.get(
    "/",
    response_model=List[schemas.Activity],
    summary="Список всех видов деятельности",
    description="Возвращает полный список всех видов деятельности с древовидной структурой (до 3 уровней вложенности)."
)
def get_activities(db: Session = Depends(get_db)):
    """Возвращает дерево видов деятельности (до 3 уровней)."""
    return crud.build_activity_tree(db, parent_id=None, depth=1, max_depth=3)


@router.get(
    "/organizations",
    response_model=List[schemas.Organization],
    summary="Поиск организаций по названию вида деятельности",
    description=(
        "Ищет организации по названию вида деятельности (например, 'Еда'), "
        "включая все вложенные виды деятельности до 3 уровня."
    ),
)
def search_organizations_by_activity_name(q: str, db: Session = Depends(get_db)):
    """Поиск организаций по названию вида деятельности (до 3 уровней вложенности)."""
    return crud.get_organizations_by_activity_name(db, q, max_depth=3)
