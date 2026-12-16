from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.purchases import Category, Create, Record
from services import purchases_service as service

router = APIRouter(tags=["Wydatki na kolekcję"])

@router.get("/purchases", response_model=list[Record])
def listing(
    category: Category | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], category)

@router.post("/purchases", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/summary")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.delete(
    "/purchases/{purchase_id}",
    status_code=204,
    response_class=Response,
)
def remove(purchase_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.remove(db, user["id"], purchase_id)
    return None