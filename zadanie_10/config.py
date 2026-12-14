import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Wypożyczalnia aparatury pomiarowej"

UI = {
    "fields": [
        {
            "name": "name",
            "label": "Nazwa urządzenia",
            "type": "text",
            "minlength": 1,
            "maxlength": 150,
        },
        {
            "name": "reg_no",
            "label": "Numer ewidencyjny",
            "type": "text",
            "pattern": "[A-Z]{3}-[0-9]{4}",
            "placeholder": "APR-0341",
        },
        {
            "name": "calib_year",
            "label": "Rok kalibracji",
            "type": "number",
            "min": 2000,
            "max": "year",
            "integer": True,
        },
    ],
    "columns": [
        ["name", "Nazwa"],
        ["reg_no", "Nr ewid."],
        ["calib_year", "Kalibracja"],
        ["due_date", "Termin zwrotu"],
        ["days_overdue", "Dni po terminie"],
    ],
    "filters": [
        {
            "name": "q",
            "label": "Szukaj nazwy",
            "type": "text",
            "required": False,
        }
    ],
    "toggle": "Tylko przetrzymane",
    "title": TITLE,
    "number": 10,
    "domain": "apparatus",
    "summary": "overdue",
    "mode": "apparatus",
}