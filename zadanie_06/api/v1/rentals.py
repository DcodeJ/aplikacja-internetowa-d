from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.rentals import Create, Record
from services import rentals_service as service

router = APIRouter(tags=["Wynajem sprzętu scenicznego"])

@router.get("/rentals", response_model=list[Record])
def listing(q: str = "", db=Depends(get_db), user=Depends(current_user)):
    return service.listing(db, user["id"], q)

@router.post("/rentals", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/tiers")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.delete("/rentals/{rental_id}", status_code=204)
def remove(rental_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.remove(db, user["id"], rental_id)
    return Response(status_code=204)
    