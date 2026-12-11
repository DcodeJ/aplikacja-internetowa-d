import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Ścieżka wdrożenia pracownika"
STAGES = ("formalnosci", "sprzet", "szkolenia", "dostepy", "praca")

UI = {
    "fields": [
        {
            "name": "name",
            "label": "Nazwa kroku",
            "type": "text",
            "minlength": 5,
            "maxlength": 100,
        },
        {
            "name": "stage",
            "label": "Obszar",
            "type": "select",
            "options": list(STAGES),
        },
        {
            "name": "depends_on",
            "label": "Numer poprzedniego kroku",
            "type": "number",
            "min": 1,
            "integer": True,
            "required": False,
        },
    ],
    "columns": [
        ["id", "#"],
        ["name", "Zadanie"],
        ["stage", "Obszar"],
        ["depends_on", "Wymaga #"],
        ["state", "Stan"],
        ["done_date", "Wykonano"],
    ],
    "filters": [
        {
            "name": "stage",
            "label": "Obszar",
            "type": "select",
            "options": list(STAGES),
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 7,
    "domain": "steps",
    "summary": "progress",
    "mode": "steps",
}