from typing import List, Optional
from pydantic import BaseModel


class OrganizationPhoneBase(BaseModel):
    phone: str


class OrganizationPhone(OrganizationPhoneBase):
    id: int

    class Config:
        orm_mode = True


class BuildingBase(BaseModel):
    address: str
    latitude: float
    longitude: float


class Building(BuildingBase):
    id: int

    class Config:
        orm_mode = True


class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None


class Activity(ActivityBase):
    id: int
    children: List["Activity"] = []

    class Config:
        orm_mode = True


class OrganizationBase(BaseModel):
    name: str
    building_id: int


class Organization(OrganizationBase):
    id: int
    phones: List[OrganizationPhone] = []
    activities: List[Activity] = []

    class Config:
        orm_mode = True


Activity.model_rebuild()
