import json
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from database.models import Detection

def create_detection(db, plate_number, state, district, image_path=None,
                     crop_path=None, source_type="image", confidence=None,
                     raw_tokens=None, frame_number=None):
    detection = Detection(
        plate_number=plate_number, state=state, district=district,
        timestamp=datetime.utcnow(), image_path=image_path, crop_path=crop_path,
        source_type=source_type, confidence=confidence,
        raw_tokens=json.dumps(raw_tokens) if raw_tokens else None,
        frame_number=frame_number,
    )
    db.add(detection); db.commit(); db.refresh(detection)
    return detection

def get_all_detections(db, limit=100, offset=0, plate_filter=None, state_filter=None):
    q = db.query(Detection)
    if plate_filter: q = q.filter(Detection.plate_number.ilike(f"%{plate_filter}%"))
    if state_filter: q = q.filter(Detection.state.ilike(f"%{state_filter}%"))
    return q.order_by(desc(Detection.timestamp)).offset(offset).limit(limit).all()

def get_detections_count(db): return db.query(Detection).count()

def delete_detection(db, detection_id):
    d = db.query(Detection).filter(Detection.id == detection_id).first()
    if d: db.delete(d); db.commit(); return True
    return False

def get_stats(db):
    total = db.query(Detection).count()
    state_counts = (db.query(Detection.state, func.count(Detection.id).label("count"))
                    .group_by(Detection.state).order_by(desc("count")).limit(10).all())
    recent = db.query(Detection).order_by(desc(Detection.timestamp)).limit(5).all()
    return {
        "total_detections": total,
        "top_states": [{"state": s, "count": c} for s, c in state_counts],
        "recent_detections": [r.to_dict() for r in recent],
    }
