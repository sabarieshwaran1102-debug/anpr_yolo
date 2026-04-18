# Models Directory

Place your YOLOv8 model weights here:

## Required File:
- `best.pt` - YOLOv8 model trained for Indian license plate detection

## Model Requirements:
- YOLOv8 format (.pt weights file)
- Trained to detect license plate regions in images
- Input size: 640x640 (recommended)
- Confidence threshold: 0.4 (configurable in backend)

## How to Get Model:
1. Train your own YOLOv8 model on Indian license plate dataset
2. Or use pre-trained model from reliable source
3. Ensure the model is specifically trained for Indian vehicle plates

## File Structure:
```
models/
└── best.pt
```

The backend will automatically look for `best.pt` in this directory.
You can also customize the path by setting `YOLO_MODEL_PATH` in `backend/.env`.
