import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Rezerwacja boisk miejskich"

PITCHES = (
    "Orlik Północ",
    "Orlik Południe",
    "Hala Miejska",
)


UI = {
    "fields": [
        {
            "name": "pitch",
            "label": "Boisko",
            "type": "select",
            "options": list(PITCHES),
        },
        {
            "name": "date",
            "label": "Data",
            "type": "date",
        },
        {
            "name": "start_time",
            "label": "Początek",
            "type": "time",
            "min": "08:00",
            "max": "20:00",
        },
        {
            "name": "duration_min",
            "label": "Czas (min)",
            "type": "select",
            "options": [60, 90, 120, 180],
            "integer": True,
        },
        {
            "name": "team",
            "label": "Drużyna",
            "type": "text",
            "minlength": 2,
            "maxlength": 60,
        },
    ],
    "columns": [
        ["date", "Data"],
        ["start_time", "Początek"],
        ["duration_min", "Minuty"],
        ["end_time", "Koniec"],
        ["pitch", "Boisko"],
        ["team", "Drużyna"],
    ],
    "filters": [
        {
            "name": "pitch",
            "label": "Boisko",
            "type": "select",
            "options": list(PITCHES),
            "required": False,
        },
        {
            "name": "date",
            "label": "Data",
            "type": "date",
            "required": False,
        },
    ],
    "title": TITLE,
    "number": 11,
    "domain": "pitch_slots",
    "summary": "usage",
    "mode": "delete",
}