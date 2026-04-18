import os, numpy as np, cv2
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database.models import get_db
from database.crud import create_detection
from core.anpr_pipeline import run_anpr_pipeline
from utils.helpers import image_to_base64, get_model_path, get_output_dir

router = APIRouter()

@router.post("/detect")
async def detect_plate(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(400, "Cannot decode image")
    try:
        result = run_anpr_pipeline(image, get_model_path(), get_output_dir(), 0.4)
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except Exception as e:
        raise HTTPException(500, f"Pipeline failed: {e}")

    plates_response = []
    valid_count = 0
    for plate_data in result["plates"]:
        crop_b64 = None
        if plate_data.get("crop_path") and os.path.exists(plate_data["crop_path"]):
            crop_b64 = image_to_base64(plate_data["crop_path"])
        db_record = None
        if plate_data["valid"]:
            valid_count += 1
            db_record = create_detection(
                db=db, plate_number=plate_data["plate"],
                state=plate_data["state"], district=plate_data["district"],
                image_path=result.get("annotated_image_path"),
                crop_path=plate_data.get("crop_path"), source_type="image",
                raw_tokens=plate_data.get("raw_tokens"),
            )
        plates_response.append({
            "plate": plate_data.get("plate"), "state": plate_data.get("state","Unknown"),
            "district": plate_data.get("district","Unknown"), "bbox": plate_data.get("bbox"),
            "valid": plate_data.get("valid", False), "raw_tokens": plate_data.get("raw_tokens",[]),
            "crop_image_b64": crop_b64, "timestamp": datetime.utcnow().isoformat(),
            "db_id": db_record.id if db_record else None,
        })
    annotated_b64 = None
    if result.get("annotated_image_path") and os.path.exists(result["annotated_image_path"]):
        annotated_b64 = image_to_base64(result["annotated_image_path"])
    return JSONResponse({
        "plates": plates_response, "annotated_image_b64": annotated_b64,
        "total_detected": len(result["plates"]), "valid_count": valid_count,
    })
