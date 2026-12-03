from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.textbooks import Create, Rating, Record
from services import textbooks_service as service

router = APIRouter(tags=["Katalog podręczników z ocenami"])

@router.get("/textbooks", response_model=list[Record])
def listing(q: str = "", db=Depends(get_db), user=Depends(current_user)):
    return service.listing(db, user["id"], q)

@router.post("/textbooks", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/ranking", response_model=list[Record])
def ranking(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.put("/textbooks/{id}/rating", response_model=Record)
def rate(id: int, data: Rating, db=Depends(get_db), user=Depends(csrf)):
    return service.rate(db, user["id"], id, data)

@router.delete(
    "/textbooks/{id}/rating",
    status_code=204,
    response_class=Response,
)

def unrate(id: int, db=Depends(get_db), user=Depends(csrf)):
    service.unrate(db, user["id"], id)
    return None