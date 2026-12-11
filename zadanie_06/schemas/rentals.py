from pydantic import BaseModel, Field
from schemas.base import FutureDate, Input

class Create(Input):
    item: str = Field(min_length=3, max_length=60)
    date: FutureDate
    days: int = Field(ge=1, le=60)

class Record(BaseModel):
    id: int
    item: str
    date: str
    days: int
    fee_gr: int
    fee: str
    breakdown: list[dict]
    breakdown_text: str