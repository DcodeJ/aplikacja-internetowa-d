from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input

Stage = Literal["formalnosci", "sprzet", "szkolenia", "dostepy", "praca"]

class Create(Input):
    name: str = Field(min_length=5, max_length=100)
    stage: Stage
    depends_on: int | None = Field(default=None, ge=1)

class Record(BaseModel):
    id: int
    name: str
    stage: Stage
    depends_on: int | None
    done_date: str | None
    state: str
    blocked: bool