from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input

Priority = Literal["chlodniczy", "zwykly", "gabaryt"]

class Create(Input):
    shipment: str = Field(min_length=5, max_length=80)
    priority: Priority
    pallets: int = Field(ge=1, le=33)

class Record(BaseModel):
    id: int
    shipment: str
    priority: Priority
    pallets: int
    submitted_date: str
    position: int