from pydantic import BaseModel, Field

from config import CURRENT_YEAR
from schemas.base import Input

class Create(Input):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=120)
    year: int = Field(ge=1950, le=CURRENT_YEAR)

class Rating(Input):
    rating: int = Field(ge=1, le=5, strict=True)

class Record(BaseModel):
    id: int
    title: str
    author: str
    year: int
    average: float | None
    rating_count: int
    my_rating: int | None