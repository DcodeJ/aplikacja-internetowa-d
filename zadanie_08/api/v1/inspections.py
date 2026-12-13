from fastapi import APIRouter, Depends
from api.deps import csrf, current_user
from db import get_db
from schemas.inspections import Create, Record, Renewal, Status
from services import inspections_service as service

router = APIRouter(tags=["Przeglądy w budynku"])

@router.get("/inspections", response_model=list[Record])
def listing(
    status: Status | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], status)

@router.post("/inspections", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/expiry")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.post(
    "/inspections/{inspection_id}/renewal",
    response_model=Record,
)
def renew(
    inspection_id: int,
    data: Renewal,
    db=Depends(get_db),
    user=Depends(csrf),
):
    return service.renew(db, user["id"], inspection_id, data)