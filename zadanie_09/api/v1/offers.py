from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.offers import Category, Create, Match, Record
from services import offers_service as service

router = APIRouter(tags=["Wymiana nadwyżek między lokalami"])

@router.get("/offers", response_model=list[Record])
def listing(
    category: Category | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], category)

@router.post("/offers", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/matches")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.post("/offers/{offer_id}/match", response_model=Record)
def match(
    offer_id: int,
    data: Match,
    db=Depends(get_db),
    user=Depends(csrf),
):
    return service.match(db, user["id"], offer_id, data)

@router.delete("/offers/{offer_id}/match", status_code=204)
def unmatch(
    offer_id: int,
    db=Depends(get_db),
    user=Depends(csrf),
):
    service.unmatch(db, user["id"], offer_id)
    return Response(status_code=204)