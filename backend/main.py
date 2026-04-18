import logging, os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from database.models import create_tables
from routers import detect, history, video
from utils.helpers import ensure_dirs

logging.basicConfig(level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_dirs(); create_tables()
    yield

app = FastAPI(title="ANPR - Indian Number Plate Recognition",
    version="1.0.0", lifespan=lifespan, docs_url="/api/docs")

app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:3000","http://localhost:5173","http://127.0.0.1:3000"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

output_dir = os.path.join(os.path.dirname(__file__), "output_steps")
os.makedirs(output_dir, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=output_dir), name="outputs")

app.include_router(detect.router, prefix="/api", tags=["Detection"])
app.include_router(history.router, prefix="/api", tags=["History"])
app.include_router(video.router, prefix="/api", tags=["Video"])

@app.get("/")
async def root():
    return JSONResponse({"message": "ANPR Backend running", "docs": "/api/docs"})

@app.get("/health")
async def health():
    return JSONResponse({"status": "ok"})
