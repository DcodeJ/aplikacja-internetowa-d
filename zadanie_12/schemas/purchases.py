from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input, PastDate

Category = Literal[
    "games",
    "expansions",
    "sleeves",
    "shipping",
    "other",
]

class Create(Input):
    date: PastDate
    description: str = Field(min_length=5, max_length=120)
    category: Category
    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    collectors_count: int = Field(gt=0)

class Record(BaseModel):
    id: int
    date: str
    description: str
    category: str
    amount: str
    collectors_count: int
    per_collector: str