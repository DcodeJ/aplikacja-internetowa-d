from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input, PastDate

Kind = Literal["doladowanie", "tankowanie"]

class Create(Input):
    date: PastDate
    description: str = Field(min_length=5, max_length=120)
    kind: Kind
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

class Record(BaseModel):
    id: int
    date: str
    description: str
    kind: Kind
    amount: str
    balance_after: str
    is_last: bool