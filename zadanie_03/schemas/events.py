from pydantic import BaseModel, Field
from schemas.base import FutureDate, Input

class Create(Input):
    name: str = Field(min_length=5, max_length=100)
    venue: str = Field(min_length=3, max_length=60)
    date: FutureDate
    capacity: int = Field(ge=1, le=300)

class Record(BaseModel):
    id: int
    name: str
    venue: str
    date: str
    capacity: int
    taken: int
    free: int
    mine: bool