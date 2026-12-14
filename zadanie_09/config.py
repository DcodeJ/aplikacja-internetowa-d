import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Wymiana nadwyżek między lokalami"

CATEGORIES = ("nabial", "warzywa", "pieczywo", "napoje", "inne")
SIDES = ("oddam", "potrzebuje")

UI = {
    "fields": [
        {
            "name": "product",
            "label": "Produkt",
            "type": "text",
            "minlength": 3,
            "maxlength": 80,
        },
        {
            "name": "category",
            "label": "Kategoria",
            "type": "select",
            "options": list(CATEGORIES),
        },
        {
            "name": "side",
            "label": "Strona",
            "type": "select",
            "options": list(SIDES),
        },
    ],
    "columns": [
        ["id", "#"],
        ["product", "Produkt"],
        ["category", "Kategoria"],
        ["side", "Strona"],
        ["matched_with", "Para #"],
        ["matched_item", "Produkt partnera"],
    ],
    "filters": [
        {
            "name": "category",
            "label": "Kategoria",
            "type": "select",
            "options": list(CATEGORIES),
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 9,
    "domain": "offers",
    "summary": "matches",
    "mode": "offers",
}