from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from schemas.base import Input, PastDate, StrictFutureDate

Status = Literal["wazny", "wygasa", "wygasly"]

class Create(Input):
    location: str = Field(min_length=3, max_length=80)
    kind: Literal["gazowy", "kominiarski", "elektryczny"]
    issued_date: PastDate
    valid_until: date

    @model_validator(mode="after")
    def check_dates(self):
        if self.valid_until <= self.issued_date:
            raise ValueError(
                "Data ważności musi być późniejsza niż data wystawienia."
            )
        return self

class Renewal(Input):
    valid_until: StrictFutureDate

class Record(BaseModel):
    id: int
    location: str
    kind: str
    issued_date: str
    valid_until: str
    days_left: int
    status: Status