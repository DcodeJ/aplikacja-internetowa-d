from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.apparatus import Checkout, Create, Record
from services import apparatus_service as service

router = APIRouter(tags=["Wypożyczalnia aparatury pomiarowej"])

@router.get("/apparatus", response_model=list[Record])
def listing(
    q: str = "",
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], q)

@router.post("/apparatus", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/overdue")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.post("/apparatus/{device_id}/checkout", response_model=Record)
def checkout(
    device_id: int,
    data: Checkout,
    db=Depends(get_db),
    user=Depends(csrf),
):
    return service.checkout(db, user["id"], device_id, data)

@router.delete("/apparatus/{device_id}/checkout", status_code=204)
def checkin(
    device_id: int,
    db=Depends(get_db),
    user=Depends(csrf),
):
    service.checkin(db, user["id"], device_id)
    return Response(status_code=204)