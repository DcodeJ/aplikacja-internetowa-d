from pydantic import BaseModel, Field
from config import CURRENT_YEAR
from schemas.base import FutureDate, Input

class Create(Input):
    name: str = Field(min_length=1, max_length=150)
    reg_no: str = Field(pattern=r"^[A-Z]{3}-[0-9]{4}$")
    calib_year: int = Field(ge=2000, le=CURRENT_YEAR)

class Checkout(Input):
    due_date: FutureDate

class Record(BaseModel):
    id: int
    name: str
    reg_no: str
    calib_year: int
    due_date: str | None
    days_overdue: int | None