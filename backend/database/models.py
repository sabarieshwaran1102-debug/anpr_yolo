from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "database", "anpr.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
DATABASE_URL = f"sqlite:///{DB_PATH}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Detection(Base):
    __tablename__ = "detections"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plate_number = Column(String(20), nullable=False, index=True)
    state = Column(String(100), nullable=False, default="Unknown")
    district = Column(String(200), nullable=False, default="Unknown")
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    image_path = Column(Text, nullable=True)
    crop_path = Column(Text, nullable=True)
    source_type = Column(String(20), nullable=False, default="image")
    confidence = Column(Float, nullable=True)
    raw_tokens = Column(Text, nullable=True)
    frame_number = Column(Integer, nullable=True)

    def to_dict(self):
        return {
            "id": self.id, "plate_number": self.plate_number,
            "state": self.state, "district": self.district,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "image_path": self.image_path, "crop_path": self.crop_path,
            "source_type": self.source_type, "confidence": self.confidence,
            "raw_tokens": self.raw_tokens, "frame_number": self.frame_number,
        }

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
