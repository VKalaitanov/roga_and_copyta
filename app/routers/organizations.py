from typing import List, Optional
from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.models import Organization
from app.utils import SecureAPIRouter

router = SecureAPIRouter(prefix="/organizations", tags=["Organizations"])


@router.get(
    "/{organization_id}",
    response_model=schemas.Organization,
    summary="Информация об организации по ID",
    description="Возвращает полную информацию об организации по её идентификатору (с деревом активностей)."
)
def get_organization(organization_id: int, db: Session = Depends(get_db)):
    """Получение информации об организации по ID (с 3 уровнями вложенности активностей)."""
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")

    crud.attach_children_to_activities(db, organization.activities, max_depth=3)
    return organization


@router.get(
    "/search/by-name",
    response_model=List[schemas.Organization],
    summary="Поиск организаций по названию",
    description="Ищет организации по названию (частичное совпадение) с деревом активностей (до 3 уровней)."
)
def search_organizations_by_name(
    q: str = Query(..., description="Название организации"), db: Session = Depends(get_db)
):
    """Поиск организаций по названию (нечувствительный к регистру, с 3 уровнями вложенности активностей)."""
    return crud.get_organizations_by_name(db, q)


@router.get(
    "/by-building/{building_id}",
    response_model=List[schemas.Organization],
    summary="Список организаций в здании",
    description="Возвращает список всех организаций в указанном здании (с деревом активностей)."
)
def search_organizations_by_building(building_id: int, db: Session = Depends(get_db)):
    """Получение списка организаций в здании (с 3 уровнями вложенности активностей)."""
    return crud.get_organizations_by_building(db, building_id)


@router.get(
    "/by-activity/{activity_id}",
    response_model=List[schemas.Organization],
    summary="Список организаций по ID вида деятельности",
    description="Возвращает список организаций по ID вида деятельности (включая вложенные категории до 3 уровней)."
)
def search_organizations_by_activity(activity_id: int, db: Session = Depends(get_db)):
    """Получение списка организаций по ID вида деятельности (до 3 уровней вложенности активностей)."""
    return crud.get_organizations_by_activity(db, activity_id, max_depth=3)


@router.get(
    "/search/location",
    response_model=List[schemas.Organization],
    summary="Список организаций по координатам",
    description=(
        "Возвращает список организаций, находящихся либо в пределах заданного радиуса от точки "
        "(lat, lon), либо в прямоугольной области (lat_min, lat_max, lon_min, lon_max)."
    ),
)
def search_organizations_by_location(
    db: Session = Depends(get_db),
    lat: float = Query(..., description="Широта центральной точки"),
    lon: float = Query(..., description="Долгота центральной точки"),
    radius: Optional[float] = Query(None, description="Радиус поиска (в км)"),
    lat_min: Optional[float] = Query(None),
    lat_max: Optional[float] = Query(None),
    lon_min: Optional[float] = Query(None),
    lon_max: Optional[float] = Query(None),
):
    """
    Поиск организаций:
    - Либо в пределах заданного **радиуса** от точки (lat, lon)
    - Либо в пределах **прямоугольной области**, заданной lat_min, lat_max, lon_min, lon_max
    Все результаты содержат дерево активностей до 3 уровней.
    """
    if radius is not None:
        return crud.get_organizations_near(db, lat, lon, radius)

    if None not in (lat_min, lat_max, lon_min, lon_max):
        return crud.get_organizations_in_area(db, lat_min, lat_max, lon_min, lon_max)

    raise HTTPException(status_code=400, detail="Необходимо указать radius или координаты области")
