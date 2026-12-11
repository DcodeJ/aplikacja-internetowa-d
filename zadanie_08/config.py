import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Przeglądy w budynku"
WARN_DAYS = 45

UI = {
    "fields": [
        {
            "name": "location",
            "label": "Miejsce",
            "type": "text",
            "minlength": 3,
            "maxlength": 80,
        },
        {
            "name": "kind",
            "label": "Rodzaj",
            "type": "select",
            "options": ["gazowy", "kominiarski", "elektryczny"],
        },
        {
            "name": "issued_date",
            "label": "Wystawiono",
            "type": "date",
            "max": "today",
        },
        {
            "name": "valid_until",
            "label": "Ważne do",
            "type": "date",
        },
    ],
    "columns": [
        ["location", "Miejsce"],
        ["kind", "Rodzaj"],
        ["issued_date", "Wystawiono"],
        ["valid_until", "Ważne do"],
        ["days_left", "Dni"],
        ["status", "Stan"],
    ],
    "filters": [
        {
            "name": "status",
            "label": "Stan",
            "type": "select",
            "options": ["wazny", "wygasa", "wygasly"],
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 8,
    "domain": "inspections",
    "summary": "expiry",
    "mode": "inspections",
}