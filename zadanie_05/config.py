import os
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_PATH = os.environ["DATABASE_PATH"]
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
CURRENT_YEAR = date.today().year

TITLE = "Karta paliwowa kierowcy"
OPERATION_KINDS = ("doladowanie", "tankowanie")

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
            "name": "kind",
            "label": "Rodzaj",
            "type": "select",
            "options": list(OPERATION_KINDS),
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
    ],
    "columns": [
        ["date", "Data"],
        ["description", "Opis"],
        ["kind", "Rodzaj"],
        ["amount", "Kwota (zł)"],
        ["balance_after", "Saldo po (zł)"],        
    ],
    "filters": [
        {
            "name": "kind",
            "label": "Rodzaj",
            "type": "select",
            "options": list(OPERATION_KINDS),
            "required": False,
        }
    ],
    "title": TITLE,
    "number": 5,
    "domain": "operations",
    "summary": "balance",
    "mode": "operations",
}