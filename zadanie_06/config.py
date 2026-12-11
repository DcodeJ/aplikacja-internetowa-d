import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Wynajem sprzętu scenicznego"
RATE_TIERS = ((3, 15000), (7, 12000), (None, 9000))

UI = {
    "fields": [
        {
            "name": "item",
            "label": "Nazwa sprzętu",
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
            "name": "days",
            "label": "Dni wynajmu",
            "type": "number",
            "min": 1,
            "max": 60,
            "integer": True,
        },
    ],
    "columns": [
        ["item", "Sprzęt"],
        ["date", "Data"],
        ["days", "Dni"],
        ["breakdown_text", "Rozbicie na progi"],
        ["fee", "Opłata (zł)"],
    ],
    "filters": [
        {
            "name": "q",
            "label": "Szukaj sprzętu",
            "type": "text",
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 6,
    "domain": "rentals",
    "summary": "tiers",
    "mode": "delete",
}