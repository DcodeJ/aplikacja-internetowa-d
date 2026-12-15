from datetime import date
from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.pitch_slots import Create, Pitch, Record
from services import pitch_slots_service as service

router = APIRouter(tags=["Rezerwacja boisk miejskich"])

@router.get("/pitch_slots", response_model=list[Record])
def listing(
    pitch: Pitch | None = None,
    date: date | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], pitch, date)

@router.post("/pitch_slots", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/usage")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.delete(
    "/pitch_slots/{slot_id}",
    status_code=204,
    response_class=Response,
)
def remove(slot_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.remove(db, user["id"], slot_id)
    return None