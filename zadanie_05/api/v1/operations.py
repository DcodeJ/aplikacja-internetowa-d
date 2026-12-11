from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.operations import Create, Kind, Record
from services import operations_service as service

router = APIRouter(tags=["Karta paliwowa kierowcy"])

@router.get("/operations", response_model=list[Record])
def listing(
    kind: Kind | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], kind)

@router.post("/operations", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/balance")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.delete("/operations/{operation_id}", status_code=204)
def remove(operation_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.remove(db, user["id"], operation_id)
    return Response(status_code=204)