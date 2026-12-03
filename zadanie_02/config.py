import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year
TITLE = "Katalog podręczników z ocenami"

UI = {
    "fields": [
        {
            "name": "title",
            "label": "Tytuł",
            "type": "text",
            "maxlength": 200,
        },
        {
            "name": "author",
            "label": "Autor",
            "type": "text",
            "maxlength": 120,
        },
        {
            "name": "year",
            "label": "Rok wydania",
            "type": "number",
            "min": 1950,
            "max": "year",
            "integer": True,
        },
    ],
    "columns": [
        ["title", "Tytuł"],
        ["author", "Autor"],
        ["year", "Rok"],
        ["average", "Średnia"],
        ["rating_count", "Liczba ocen"],
    ],
    "filters": [
        {
            "name": "q",
            "label": "Szukaj tytułu",
            "type": "text",
            "required": False,
        }
    ],
    "title": "Katalog podręczników z ocenami",
    "number": 2,
    "domain": "textbooks",
    "summary": "ranking",
    "mode": "ratings",
}