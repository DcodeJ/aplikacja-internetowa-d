from fastapi import APIRouter, Depends, Response
from api.deps import csrf, current_user
from db import get_db
from schemas.steps import Create, Record, Stage
from services import steps_service as service

router = APIRouter(tags=["Ścieżka wdrożenia pracownika"])

@router.get("/steps", response_model=list[Record])
def listing(
    stage: Stage | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    return service.listing(db, user["id"], stage)

@router.post("/steps", status_code=201, response_model=Record)
def create(data: Create, db=Depends(get_db), user=Depends(csrf)):
    return service.create(db, user["id"], data)

@router.get("/progress")
def summary_view(db=Depends(get_db), user=Depends(current_user)):
    return service.summary(db, user["id"])

@router.post("/steps/{step_id}/done", response_model=Record)
def done(step_id: int, db=Depends(get_db), user=Depends(csrf)):
    return service.done(db, user["id"], step_id)

@router.delete("/steps/{step_id}/done", status_code=204)
def undo(step_id: int, db=Depends(get_db), user=Depends(csrf)):
    service.undo(db, user["id"], step_id)
    return Response(status_code=204)