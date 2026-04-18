from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database.models import get_db
from database.crud import get_all_detections, get_detections_count, delete_detection, get_stats

router = APIRouter()

@router.get("/history")
async def get_history(db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    plate: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None)):
    detections = get_all_detections(db, limit, offset, plate, state)
    return JSONResponse({
        "detections": [d.to_dict() for d in detections],
        "total": get_detections_count(db), "limit": limit, "offset": offset,
    })

@router.get("/history/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    return JSONResponse(get_stats(db))

@router.delete("/history/{detection_id}")
async def delete_record(detection_id: int, db: Session = Depends(get_db)):
    from fastapi import HTTPException
    if not delete_detection(db, detection_id):
        raise HTTPException(404, "Detection not found")
    return JSONResponse({"message": f"Detection {detection_id} deleted"})
