<<<<<<< HEAD
# 🚗 ANPR System - Indian Vehicle Plate Recognition

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111.0-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3.1-blue.svg)](https://reactjs.org)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-8.2.18-red.svg)](https://ultralytics.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive Automatic Number Plate Recognition (ANPR) system specifically designed for Indian vehicles, featuring advanced two-line license plate detection, YOLOv8 object detection, and intelligent OCR processing with complete RTO database integration.

## ✨ Key Features

- **🎯 Advanced Detection**: YOLOv8 for precise license plate region detection
- **🔤 Two-Line OCR**: Intelligent line detection and sequential reading (top→bottom)
- **🧠 Smart Correction**: Position-aware character mapping and format validation
- **🇮🇳 Indian Format**: Strict compliance with `XX##X####` plate patterns
- **🔄 Multi-Engine**: PaddleOCR primary with EasyOCR fallback
- **📊 Real-time Analytics**: Live processing with statistics dashboard
- **💾 Data Persistence**: SQLite database with search and filtering
- **🎨 Modern UI**: React frontend with TailwindCSS and responsive design

## Features

- **🎯 YOLOv8 Detection**: Advanced license plate detection using state-of-the-art YOLOv8
- **🔤 PaddleOCR Recognition**: High-accuracy optical character recognition
- **🗺️ Complete RTO Database**: Full Tamil Nadu RTO database + major states coverage
- **📹 Video Processing**: Frame-by-frame analysis with configurable skip rates
- **🎨 Modern UI**: Dark theme React frontend with TailwindCSS
- **💾 SQLite Database**: Persistent storage with filtering and pagination
- **🔄 Real-time Processing**: Live detection with visual feedback
- **📊 Analytics Dashboard**: Statistics and insights dashboard

## Architecture

```
anpr_system/
├── backend/                 # FastAPI Python backend
│   ├── core/               # ANPR pipeline & RTO database
│   ├── database/           # SQLAlchemy models & CRUD
│   ├── routers/            # API endpoints
│   └── utils/              # Helper functions
├── frontend/               # React Vite frontend
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Page components
│   │   └── services/       # API service layer
└── models/                 # YOLOv8 model weights
```

## ANPR Pipeline

The system uses a sophisticated 8-step pipeline:

1. **YOLOv8 Detection** - Locate plate regions with confidence scoring
2. **Smart Cropping** - 15% horizontal, 25% vertical padding
3. **Image Preprocessing**:
   - 2x cubic interpolation resize
   - Grayscale conversion
   - Bilateral filtering (11,17,17)
   - Histogram equalization
   - Adaptive threshold (MEAN_C)
   - Morphological cleaning (2x2 kernel)
4. **Dual OCR Pass** - Run on both grayscale and threshold images
5. **Smart Correction** - Fix common OCR confusions (O→0, I→1, etc.)
6. **Regex Validation** - Indian plate format: `[A-Z]{2}[0-9]{2,3}[A-Z]{1,2}[0-9]{4}`
7. **RTO Lookup** - Extended key first (TN16Z), fallback to base (TN16)
8. **Database Storage** - Persistent SQLite storage with metadata

## 🚀 Quick Start

### 📋 Prerequisites
- **Python 3.10+** (required for PaddleOCR compatibility)
- **Node.js 16+** (for frontend development)
- **YOLOv8 model weights** (`best.pt` for license plate detection)

### ⚙️ Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/anpr-system.git
cd anpr-system
```

#### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
```

#### 4. Model Placement
```bash
# Place your YOLOv8 model in the models directory
cp your-best.pt models/best.pt
```

### 🏃‍♂️ Running the System

#### Option 1: Development Mode
```bash
# Terminal 1 - Backend
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend  
cd frontend
npm run dev
```

#### Option 2: Using Batch Scripts (Windows)
```bash
# Run both services
start_windows.bat
```

### 🌐 Access Points
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs

#### STEP 2 - Install backend:
```bash
cd anpr_system/backend
python -m venv venv
venv\Scripts\activate         # Windows
source venv/bin/activate      # Linux/Mac
pip install -r requirements.txt
```

#### STEP 3 - Install frontend:
```bash
cd anpr_system/frontend
npm install
```

#### STEP 4 - Run the system:

**Windows (Recommended):**
```bash
# Double-click the batch file
start_windows.bat
```

**Manual:**
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2 - Frontend  
cd frontend
npm run dev
```

#### Access Points:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs

## Usage Guide

### Image Detection
1. Navigate to **Detect Image** page
2. Drag & drop or browse for vehicle images
3. Click **Run ANPR** to process
4. View detected plates with RTO information
5. See processing steps and intermediate results

### Video Processing
1. Navigate to **Detect Video** page  
2. Upload MP4, AVI, MOV, or MKV files
3. Adjust frame skip (1-30) for performance/accuracy balance
4. Click **Start Processing**
5. View unique plates found with frame numbers

### Dashboard Analytics
- Total detections counter
- Valid plates statistics
- State-wise distribution chart
- Recent detections timeline

### History Management
- Search by plate number or state
- Pagination for large datasets
- Delete individual records
- Filter by source type (image/video)

## API Endpoints

### Detection
- `POST /api/detect` - Process image for plate detection
- `POST /api/upload-video` - Process video file

### History  
- `GET /api/history` - Get paginated detection history
- `GET /api/history/stats` - Get dashboard statistics
- `DELETE /api/history/{id}` - Delete detection record

### Utilities
- `GET /api/docs` - Interactive API documentation
- `GET /health` - Health check endpoint

## Configuration

### Backend Environment (`backend/.env`)
```env
YOLO_MODEL_PATH=./models/best.pt
HOST=0.0.0.0
PORT=8000
```

### Frontend Environment (`frontend/.env`)
```env
VITE_API_URL=http://localhost:8000
```

## RTO Database Coverage

### Complete Coverage:
- **Tamil Nadu**: All 99+ RTO codes with extended series (TN01, TN15M, TN16Z, etc.)

### Partial Coverage:
- Kerala, Karnataka, Maharashtra, Delhi, Andhra Pradesh, Gujarat
- Uttar Pradesh, West Bengal, Telangana
- All 29 states + 7 union territories

## Model Requirements

For optimal performance, use a YOLOv8 model trained on:
- Indian license plate datasets
- Various lighting conditions
- Multiple vehicle types
- Different plate formats

## Performance Tuning

### Detection Accuracy:
- Adjust `conf_threshold` in pipeline (default: 0.4)
- Optimize frame skip for video (default: 5)
- Use high-quality input images

### Processing Speed:
- Increase frame skip for faster video processing
- Reduce image resolution for quick processing
- Use GPU acceleration for YOLOv8

## Troubleshooting

### Common Issues:

1. **Model not found error**
   - Ensure `best.pt` is in `models/` directory
   - Check `YOLO_MODEL_PATH` in `.env`

2. **Backend connection failed**
   - Verify backend is running on port 8000
   - Check CORS settings in main.py

3. **OCR accuracy low**
   - Ensure good image quality
   - Check preprocessing steps
   - Verify model training data

4. **Video processing slow**
   - Increase frame skip value
   - Use smaller video files
   - Check system resources

## Development

### Project Structure:
- **Backend**: FastAPI with SQLAlchemy ORM
- **Frontend**: React 18 with Vite, TailwindCSS
- **Database**: SQLite with auto-migration
- **ML Models**: YOLOv8 + PaddleOCR

### Adding New States:
1. Update `STATE_MAPPING` in `rto_database.py`
2. Add RTO codes to `RTO_MAPPING`
3. Test with sample plates

### Custom Pipeline Steps:
Modify `anpr_pipeline.py` to add:
- Additional preprocessing
- Custom OCR engines
- Enhanced validation rules

## License

This project is for educational and research purposes. Ensure compliance with local regulations for license plate recognition systems.

## Support

For issues and feature requests:
1. Check the troubleshooting section
2. Review API documentation at `/api/docs`
3. Verify model compatibility
4. Test with sample images/videos

---

**Built with ❤️ for Indian vehicle recognition**
=======
# anpr-system
Automatic Number Plate Recognition for Indian Vehicles
>>>>>>> 6bc0029a748e91aea6abc224f875271617c9f857
