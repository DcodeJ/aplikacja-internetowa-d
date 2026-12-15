from datetime import date
from typing import Literal
from pydantic import BaseModel, Field
from schemas.base import Input

Pitch = Literal[
    "Orlik Północ",
    "Orlik Południe",
    "Hala Miejska",
]

class Create(Input):
    pitch: Pitch
    date: date
    start_time: str = Field(
        pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$"
    )
    duration_min: Literal[60, 90, 120, 180]
    team: str = Field(min_length=2, max_length=60)

class Record(BaseModel):
    id: int
    pitch: str
    date: str
    start_time: str
    duration_min: int
    end_time: str
    team: str