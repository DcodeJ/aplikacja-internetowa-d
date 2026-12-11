from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.events import Create, Record
from services import events_service as service

router = APIRouter(tags=["Zapisy na zawody"])

@router.get("/events", response_model=list[Record])
def listing(q: str = "", db=Depends(get_db), user=Depends(current_user)):
    return service.listing(db, user["id"], q)

@router.post("/events", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/occupancy")
def occupancy(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.post("/events/{id}/signup", status_code=201, response_model=Record)
def signup(id: int, db=Depends(get_db), user=Depends(csrf)):
    return service.signup(db, user["id"], id)

@router.delete(
    "/events/{id}/signup",
    status_code=204,
    response_class=Response,
)
def withdraw(id: int, db=Depends(get_db), user=Depends(csrf)):
    service.withdraw(db, user["id"], id)
    return None
