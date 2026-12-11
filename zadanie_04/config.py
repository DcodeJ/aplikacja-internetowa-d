import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Kolejka do rampy rozładunkowej"
PRIORITIES = ("chlodniczy", "zwykly", "gabaryt")
MAX_ACTIVE = 3

UI = {
    "fields": [
        {
            "name": "shipment",
            "label": "Opis ładunku",
            "type": "text",
            "minlength": 5,
            "maxlength": 80,
        },
        {
            "name": "priority",
            "label": "Priorytet",
            "type": "select",
            "options": list(PRIORITIES),
        },
        {
            "name": "pallets",
            "label": "Liczba palet",
            "type": "number",
            "min": 1,
            "max": 33,
            "integer": True,
        },
    ],
    "columns": [
        ["position", "Pozycja"],
        ["shipment", "Ładunek"],
        ["priority", "Priorytet"],
        ["pallets", "Palety"],
        ["submitted_date", "Zgłoszono"],
    ],
    "filters": [
        {
            "name": "priority",
            "label": "Priorytet",
            "type": "select",
            "options": list(PRIORITIES),
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 4,
    "domain": "queue_entries",
    "summary": "queue",
    "mode": "delete",
}