from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.queue_entries import Create, Priority, Record
from services import queue_entries_service as service

router = APIRouter(tags=["Kolejka do rampy rozładunkowej"])

@router.get("/queue_entries", response_model=list[Record])
def listing(
    priority: Priority | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], priority)

@router.post("/queue_entries", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/queue")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.delete("/queue_entries/{entry_id}", status_code=204)
def remove(entry_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.remove(db, user["id"], entry_id)
    return Response(status_code=204)