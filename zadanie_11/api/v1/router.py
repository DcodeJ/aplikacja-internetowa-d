from copy import deepcopy
from datetime import date
from fastapi import APIRouter
from api.v1 import auth, pitch_slots
from config import CURRENT_YEAR, UI

router = APIRouter(prefix="/api")
router.include_router(auth.router)
router.include_router(pitch_slots.router)

@router.get("/meta", tags=["Konfiguracja"])
def meta():
    result = deepcopy(UI)
    result.update(today=date.today().isoformat(), year= CURRENT_YEAR)
    return result