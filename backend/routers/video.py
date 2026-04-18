import os
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database.models import get_db
from database.crud import create_detection
from core.anpr_pipeline import run_anpr_on_video
from utils.helpers import get_model_path, get_output_dir

router = APIRouter()

@router.post("/upload-video")
async def upload_video(background_tasks: BackgroundTasks,
    file: UploadFile = File(...), db: Session = Depends(get_db), frame_skip: int = 5):
    allowed = ["video/mp4","video/avi","video/x-msvideo","video/quicktime","video/x-matroska"]
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported video type: {file.content_type}")
    output_dir = get_output_dir()
    ext = os.path.splitext(file.filename)[1]
    video_path = os.path.join(output_dir, f"video_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}{ext}")
    contents = await file.read()
    with open(video_path, "wb") as f:
        f.write(contents)
    start = datetime.now()
    try:
        results = run_anpr_on_video(video_path, get_model_path(), output_dir, 0.4, frame_skip)
    except Exception as e:
        raise HTTPException(500, f"Video processing failed: {e}")
    elapsed = (datetime.now() - start).total_seconds()
    plates_response = []
    for pd in results:
        if pd.get("valid") and pd.get("plate"):
            rec = create_detection(db=db, plate_number=pd["plate"], state=pd["state"],
                district=pd["district"], image_path=pd.get("crop_path"),
                crop_path=pd.get("crop_path"), source_type="video",
                raw_tokens=pd.get("raw_tokens"), frame_number=pd.get("frame_number"))
            plates_response.append({
                "plate": pd["plate"], "state": pd["state"], "district": pd["district"],
                "frame_number": pd.get("frame_number"), "db_id": rec.id,
                "timestamp": datetime.utcnow().isoformat(),
            })
    return JSONResponse({
        "plates_found": plates_response, "total_unique_plates": len(plates_response),
        "processing_time_seconds": round(elapsed, 2),
        "frames_analyzed": f"Every {frame_skip}th frame",
    })
