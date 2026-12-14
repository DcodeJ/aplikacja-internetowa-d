from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input

Category = Literal["nabial", "warzywa", "pieczywo", "napoje", "inne"]
Side = Literal["oddam", "potrzebuje"]

class Create(Input):
    product: str = Field(min_length=3, max_length=80)
    category: Category
    side: Side

class Match(Input):
    with_id: int = Field(ge=1)

class Record(BaseModel):
    id: int
    product: str
    category: Category
    side: Side
    matched_with: int | None
    matched_item: str | None
    mine: bool