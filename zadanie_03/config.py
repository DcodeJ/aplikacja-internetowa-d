import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year
TITLE = "Zapisy na zawody"

UI = {
    "fields": [
        {
            "name": "name",
            "label": "Nazwa zawodów",
            "type": "text",
            "minlength": 5,
            "maxlength": 100,
        },
        {
            "name": "venue",
            "label": "Obiekt",
            "type": "text",
            "minlength": 3,
            "maxlength": 60,
        },
        {
            "name": "date",
            "label": "Data",
            "type": "date",
            "min": "today",
        },
        {
            "name": "capacity",
            "label": "Limit miejsc",
            "type": "number",
            "min": 1,
            "max": 300,
            "integer": True,
        },
    ],
    "columns": [
        ["name", "Zawody"],
        ["venue", "Obiekt"],
        ["date", "Data"],
        ["capacity", "Miejsca"],
        ["taken", "Zajęte"],
        ["free", "Wolne"],
    ],
    "filters": [
        {
            "name": "q",
            "label": "Szukaj nazwy",
            "type": "text",            
            "required": False,
        }
    ],
    "toggle": "Tylko z wolnymi miejscami",
    "title": "Zapisy na zawody",
    "number": 3,
    "domain": "events",
    "summary": "occupancy",
    "mode": "events",
}