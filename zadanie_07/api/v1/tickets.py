from fastapi import APIRouter, Depends
from api.deps import csrf, current_user
from db import get_db
from schemas.tickets import Change, Create, Record, Status
from services import tickets_service as service

router = APIRouter(tags=["Rejestr zgłoszeń serwisowych."])

@router.get("/tickets", response_model=list[Record])
def listing (status: Status | None = None,
             db=Depends(get_db),
             user=Depends(current_user),
             ):
    return service.listing(db, user["id"], status)

@router.post("/tickets", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/stats")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.patch("/tickets/{id}", response_model=Record)
def change(id: int, data: Change, db=Depends(get_db), user=Depends(csrf)):
    return service.change(db, user["id"], id, data)