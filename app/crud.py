from math import radians, cos, sin, asin, sqrt
from typing import List, Optional
from sqlalchemy.orm import Session
from app import models


def build_activity_tree(
    db: Session, parent_id: int = None, depth: int = 1, max_depth: int = 3
) -> List[models.Activity]:
    """
    Возвращает дерево объектов Activity (с атрибутом children) с ограничением вложенности.
    Создаёт вложенность до max_depth уровней.
    """
    activities = db.query(models.Activity).filter(models.Activity.parent_id == parent_id).all()

    for activity in activities:
        if depth < max_depth:
            activity.children = build_activity_tree(db, activity.id, depth + 1, max_depth)
        else:
            activity.children = []
    return activities


def attach_children_to_activities(db: Session, activities: List[models.Activity], max_depth: int = 3):
    """
    Добавляет к каждому объекту Activity поле children до max_depth уровней.
    """
    for activity in activities:
        activity.children = build_activity_tree(db, parent_id=activity.id, depth=2, max_depth=max_depth)


def get_organizations_by_building(db: Session, building_id: int) -> List[models.Organization]:
    """Возвращает список организаций, находящихся в заданном здании (с деревом активностей)."""
    organizations = db.query(models.Organization).filter(models.Organization.building_id == building_id).all()
    for org in organizations:
        attach_children_to_activities(db, org.activities, max_depth=3)
    return organizations


def get_organizations_by_name(db: Session, name: str) -> List[models.Organization]:
    """Ищет организации по названию (частичное совпадение, регистронезависимо) с деревом активностей."""
    organizations = db.query(models.Organization).filter(models.Organization.name.ilike(f"%{name}%")).all()
    for org in organizations:
        attach_children_to_activities(db, org.activities, max_depth=3)
    return organizations


def get_activity_with_children_ids(db: Session, activity_id: int, max_depth: int = 3) -> List[int]:
    """
    Возвращает список ID вида деятельности, включая все вложенные до max_depth.
    Использует обход в глубину с ограничением уровня вложенности.
    """
    ids = [activity_id]
    stack = [(activity_id, 1)]

    while stack:
        current, depth = stack.pop()
        if depth >= max_depth:
            continue

        children = db.query(models.Activity).filter(models.Activity.parent_id == current).all()
        for child in children:
            ids.append(child.id)
            stack.append((child.id, depth + 1))
    return ids


def get_organizations_by_activity(db: Session, activity_id: int, max_depth: int = 3) -> List[models.Organization]:
    """
    Возвращает список организаций по ID вида деятельности, включая все вложенные виды
    до указанного max_depth (с деревом активностей).
    """
    ids = get_activity_with_children_ids(db, activity_id, max_depth=max_depth)
    organizations = (
        db.query(models.Organization)
        .join(models.organization_activity)
        .filter(models.organization_activity.c.activity_id.in_(ids))
        .all()
    )
    for org in organizations:
        attach_children_to_activities(db, org.activities, max_depth=max_depth)
    return organizations


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Вычисляет расстояние между двумя координатами в км (формула гаверсинусов)."""
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * R * asin(sqrt(a))


def get_organizations_near(db: Session, lat: float, lon: float, radius: float) -> List[models.Organization]:
    """
    Возвращает организации, находящиеся в пределах заданного радиуса от указанной точки.
    """
    delta = radius / 111
    buildings = (
        db.query(models.Building)
        .filter(
            models.Building.latitude.between(lat - delta, lat + delta),
            models.Building.longitude.between(lon - delta, lon + delta),
        )
        .all()
    )

    result = []
    for building in buildings:
        if haversine(lat, lon, building.latitude, building.longitude) <= radius:
            result.extend(building.organizations)

    for org in result:
        attach_children_to_activities(db, org.activities, max_depth=3)

    return result


def get_activity_by_name(db: Session, name: str) -> Optional[models.Activity]:
    """Возвращает объект Activity по названию (частичное совпадение, регистронезависимо)."""
    return db.query(models.Activity).filter(models.Activity.name.ilike(f"%{name}%")).first()


def get_organizations_by_activity_name(db: Session, name: str, max_depth: int = 3) -> List[models.Organization]:
    """
    Ищет организации по названию вида деятельности, включая все вложенные виды до указанного max_depth (с деревом активностей).
    """
    activity = get_activity_by_name(db, name)
    if not activity:
        return []

    ids = get_activity_with_children_ids(db, activity.id, max_depth=max_depth)
    organizations = (
        db.query(models.Organization)
        .join(models.organization_activity)
        .filter(models.organization_activity.c.activity_id.in_(ids))
        .all()
    )
    for org in organizations:
        attach_children_to_activities(db, org.activities, max_depth=max_depth)

    return organizations


def get_organizations_in_area(
    db: Session, lat_min: float, lat_max: float, lon_min: float, lon_max: float
) -> List[models.Organization]:
    """Возвращает организации, находящиеся в пределах прямоугольной области (с деревом активностей)."""
    buildings = (
        db.query(models.Building)
        .filter(
            models.Building.latitude.between(lat_min, lat_max),
            models.Building.longitude.between(lon_min, lon_max),
        )
        .all()
    )

    result = []
    for building in buildings:
        result.extend(building.organizations)

    for org in result:
        attach_children_to_activities(db, org.activities, max_depth=3)

    return result
