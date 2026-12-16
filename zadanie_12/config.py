import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Wydatki na kolekcję"

COLLECTION_CATEGORIES = (
    "games",
    "expansions",
    "sleeves",
    "shipping",
    "other",
)

UI = {
    "fields": [
        {
            "name": "date",
            "label": "Data",
            "type": "date",
            "max": "today",
        },
        {
            "name": "description",
            "label": "Opis",
            "type": "text",
            "minlength": 5,
            "maxlength": 120,
        },
        {
            "name": "category",
            "label": "Kategoria",
            "type": "select",
            "options": list(COLLECTION_CATEGORIES),
        },
        {
            "name": "amount",
            "label": "Kwota (zł)",
            "type": "number",
            "min": "0.01",
            "max": "99999999.99",
            "step": "0.01",
            "money": True,
        },
        {
            "name": "collectors_count",
            "label": "Liczba kolekcjonerów",
            "type": "number",
            "min": 1,
            "integer": True,
        },
    ],
    "columns": [
        ["date", "Data"],
        ["description", "Opis"],
        ["category", "Kategoria"],
        ["amount", "Kwota (zł)"],
        ["collectors_count", "Osoby"],
        ["per_collector", "Na osobę (zł)"],
    ],
    "filters": [
        {
            "name": "category",
            "label": "Kategoria",
            "type": "select",
            "options": list(COLLECTION_CATEGORIES),
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 12,
    "domain": "purchases",
    "summary": "summary",
    "mode": "delete",
}