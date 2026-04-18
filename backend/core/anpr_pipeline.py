"""
Full ANPR pipeline: YOLOv8 -> preprocess -> PaddleOCR -> regex validate
"""
import cv2, numpy as np, re, os, datetime, logging
from typing import List, Optional, Tuple
from core.rto_database import get_district, get_state

logger = logging.getLogger(__name__)

STATE_CODES = {
    "AP","AR","AS","BR","CG","GA","GJ","HR","HP","JH","KA","KL","MP","MH",
    "MN","ML","MZ","NL","OD","PB","RJ","SK","TN","TG","TS","TR","UP","UK",
    "WB","AN","CH","DD","DL","JK","LA","LD","PY","BH"
}

_yolo_model = None
_ocr_engine = None
_easyocr_engine = None

def load_yolo_model(model_path: str):
    global _yolo_model
    if _yolo_model is None:
        from ultralytics import YOLO
        import torch
        import os
        if not os.path.exists(model_path):
            raise RuntimeError(f"YOLOv8 model not found at: {model_path}. Set YOLO_MODEL_PATH in backend/.env")
        
        # Handle PyTorch 2.6+ weights_only parameter by patching torch.load
        original_torch_load = torch.load
        def patched_torch_load(f, *args, **kwargs):
            kwargs['weights_only'] = False
            return original_torch_load(f, *args, **kwargs)
        
        # Apply patch
        torch.load = patched_torch_load
        
        try:
            _yolo_model = YOLO(model_path)
            logger.info("YOLO model loaded successfully with weights_only=False patch")
        finally:
            # Restore original torch.load
            torch.load = original_torch_load
            
    return _yolo_model

def load_ocr_engine():
    global _ocr_engine
    if _ocr_engine is None:
        from paddleocr import PaddleOCR
        _ocr_engine = PaddleOCR(use_angle_cls=True, lang='en')
    return _ocr_engine

def load_easyocr_engine():
    global _easyocr_engine
    if _easyocr_engine is None:
        import easyocr
        _easyocr_engine = easyocr.Reader(['en'], gpu=False)
    return _easyocr_engine

def clean(text: str) -> str:
    return re.sub(r'[^A-Z0-9]', '', text.upper())

def smart_correct(text: str) -> str:
    chars = list(text)
    
    # Enhanced character correction based on position and context
    for i, char in enumerate(chars):
        # State code positions (0-1) - should be letters only
        if i < 2:
            if char in ['0', '8', '5', '6', '2']:  # Numbers that look like letters
                if char == '0': chars[i] = 'O'
                elif char == '8': chars[i] = 'B'
                elif char == '5': chars[i] = 'S'
                elif char == '6': chars[i] = 'G'
                elif char == '2': chars[i] = 'Z'
        
        # District code positions (2-3) - should be numbers only
        elif i in [2, 3]:
            if char == 'O': chars[i] = '0'
            elif char == 'I': chars[i] = '1'
            elif char == 'B': chars[i] = '8'
            elif char == 'S': chars[i] = '5'
            elif char == 'G': chars[i] = '6'
            elif char == 'Z': chars[i] = '2'
        
        # Series letter position (4) - should be letter only
        elif i == 4:
            if char in ['0', '8', '5', '6', '2']:
                if char == '0': chars[i] = 'O'
                elif char == '8': chars[i] = 'B'
                elif char == '5': chars[i] = 'S'
                elif char == '6': chars[i] = 'G'
                elif char == '2': chars[i] = 'Z'
        
        # Series number positions (5+) - should be numbers only
        else:
            if char == 'O': chars[i] = '0'
            elif char == 'I': chars[i] = '1'
            elif char == 'B': chars[i] = '8'
            elif char == 'S': chars[i] = '5'
            elif char == 'G': chars[i] = '6'
            elif char == 'Z': chars[i] = '2'
    
    return "".join(chars)

def sort_ocr(result) -> List[str]:
    lines = [(line[0][0][1], line[1][0]) for line in result]
    lines.sort(key=lambda x: x[0])
    return [l[1] for l in lines]

def detect_text_lines(image: np.ndarray) -> List[np.ndarray]:
    """Detect separate text lines in license plate image"""
    # Convert to grayscale if not already
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Apply threshold to get binary image
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Find contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return [image]  # Return original if no lines detected
    
    # Sort contours by y-coordinate (top to bottom)
    contours = sorted(contours, key=lambda c: cv2.boundingRect(c)[1])
    
    # Extract line regions
    lines = []
    h, w = gray.shape
    margin = 5
    
    for contour in contours:
        x, y, w_line, h_line = cv2.boundingRect(contour)
        
        # Filter very small contours
        if w_line < w * 0.3 or h_line < h * 0.2:
            continue
        
        # Add margin and extract line
        y_start = max(0, y - margin)
        y_end = min(h, y + h_line + margin)
        x_start = max(0, x - margin)
        x_end = min(w, x + w_line + margin)
        
        line_img = gray[y_start:y_end, x_start:x_end]
        lines.append(line_img)
    
    # If no clear lines detected, return original
    if not lines:
        return [image]
    
    return lines

def multi_engine_ocr(image_variants: List[np.ndarray]) -> List[dict]:
    """
    Run multiple OCR engines with line detection for two-line plates
    """
    results = []
    
    for variant in image_variants:
        # First try to detect separate lines
        lines = detect_text_lines(variant)
        
        # Process each line separately
        line_results = []
        
        # PaddleOCR results
        try:
            paddle_ocr = load_ocr_engine()
            for line_img in lines:
                paddle_result = paddle_ocr.ocr(line_img, cls=True)
                if paddle_result and paddle_result[0]:
                    for line in paddle_result[0]:
                        bbox, (text, confidence) = line
                        line_results.append({
                            'text': text,
                            'confidence': confidence,
                            'engine': 'paddleocr',
                            'bbox': bbox,
                            'line_index': len(line_results)
                        })
        except Exception as e:
            logger.warning(f"PaddleOCR error: {e}")
        
        # EasyOCR results (fallback if available)
        try:
            easy_ocr = load_easyocr_engine()
            for line_img in lines:
                easy_result = easy_ocr.readtext(line_img)
                for bbox, text, confidence in easy_result:
                    line_results.append({
                        'text': text,
                        'confidence': confidence,
                        'engine': 'easyocr',
                        'bbox': bbox,
                        'line_index': len(line_results)
                    })
        except ImportError:
            logger.info("EasyOCR not available, using PaddleOCR only")
        except Exception as e:
            logger.warning(f"EasyOCR error: {e}")
        
        results.extend(line_results)
    
    # Sort by confidence and remove duplicates
    results.sort(key=lambda x: x['confidence'], reverse=True)
    unique_results = []
    seen_texts = set()
    
    for result in results:
        cleaned_text = clean(result['text'])
        if cleaned_text and cleaned_text not in seen_texts:
            seen_texts.add(cleaned_text)
            unique_results.append(result)
    
    return unique_results

def is_valid_plate(text: str) -> bool:
    match = re.match(r'^([A-Z]{2})(\d{2,3})([A-Z]{1,2})(\d{4})$', text)
    return bool(match) and match.group(1) in STATE_CODES

def detect_two_line_structure(tokens: List[str]) -> bool:
    """Check if tokens likely represent a two-line plate"""
    if len(tokens) < 2:
        return False
    
    # Look for patterns suggesting two-line structure
    # Common patterns: [state_code][district] and [series][number]
    for token in tokens:
        if len(token) >= 4 and any(c.isdigit() for c in token):
            return True
    return False

def extract_two_line_plate(tokens: List[str]) -> Optional[str]:
    """Extract plate from two-line format by combining tokens"""
    tokens = [clean(t) for t in tokens if len(clean(t)) >= 2]
    tokens = list(dict.fromkeys(tokens))
    if not tokens:
        return None
    
    # Sort tokens by position (top line first, bottom line second)
    # This assumes OCR returns tokens in reading order
    if len(tokens) >= 2:
        # Try different combinations
        for i in range(len(tokens)):
            for j in range(i+1, len(tokens)):
                combined = tokens[i] + tokens[j]
                plate = validate_and_format_plate(combined)
                if plate:
                    return plate
                
                # Try reverse combination
                combined_rev = tokens[j] + tokens[i]
                plate = validate_and_format_plate(combined_rev)
                if plate:
                    return plate
    
    # Fallback: try single token processing
    return extract_single_line_plate(tokens)

def validate_and_format_plate(text: str) -> Optional[str]:
    """Validate and format plate according to Indian format"""
    text = smart_correct(text)
    
    # Find state code
    for i in range(len(text) - 1):
        if text[i:i+2] in STATE_CODES:
            state_code = text[i:i+2]
            remaining = text[i+2:]
            
            # Extract district code (2-3 digits)
            district_match = re.match(r'^(\d{2,3})([A-Z]{1,2})(\d{4})$', remaining)
            if district_match:
                district = district_match.group(1)
                series = district_match.group(2)
                number = district_match.group(3)
                
                plate = f"{state_code}{district}{series}{number}"
                if is_valid_plate(plate):
                    return plate
            break
    
    return None

def extract_single_line_plate(tokens: List[str]) -> Optional[str]:
    """Fallback for single-line plate extraction"""
    merged = "".join(tokens)
    for i in range(len(merged) - 1):
        if merged[i:i+2] in STATE_CODES:
            merged = merged[i:]
            break
    merged = smart_correct(merged)
    match = re.search(r'([A-Z]{2})(\d{2,3})([A-Z]{1,2})(\d{4})', merged)
    if match:
        plate = "".join(match.groups())
        if is_valid_plate(plate):
            return plate
    return None

def extract_plate(tokens: List[str]) -> Optional[str]:
    """Main plate extraction function with two-line support"""
    if detect_two_line_structure(tokens):
        return extract_two_line_plate(tokens)
    else:
        return extract_single_line_plate(tokens)

def preprocess_plate_image(crop: np.ndarray, output_dir: str, idx: int) -> Tuple[np.ndarray, np.ndarray]:
    # Step 1: Resize 2x CUBIC
    crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    
    # Step 2: Grayscale
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    
    # Step 3: Advanced noise reduction with Non-local Means
    gray = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
    
    # Step 4: CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    gray_clahe = clahe.apply(gray)
    
    # Step 5: Gamma correction for better contrast
    gamma = 1.2
    gray_gamma = np.array(255 * (gray_clahe / 255) ** gamma, dtype='uint8')
    
    # Step 6: Bilateral filter - edge-preserving noise removal
    gray = cv2.bilateralFilter(gray_gamma, 11, 17, 17)
    
    # Step 7: Unsharp masking for edge enhancement
    gaussian = cv2.GaussianBlur(gray, (0, 0), 2.0)
    gray = cv2.addWeighted(gray, 1.5, gaussian, -0.5, 0)
    
    cv2.imwrite(os.path.join(output_dir, f"2_gray_{idx}.jpg"), gray)
    
    # Step 8: Multiple thresholding approaches
    thresh_mean = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                       cv2.THRESH_BINARY, 11, 3)
    thresh_gaussian = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                          cv2.THRESH_BINARY, 11, 3)
    
    # Step 9: Combine threshold results
    thresh = cv2.bitwise_or(thresh_mean, thresh_gaussian)
    
    # Step 10: Advanced morphological operations
    kernel_small = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    kernel_medium = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    
    # Remove small noise
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel_small)
    # Close gaps between characters
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel_medium)
    
    cv2.imwrite(os.path.join(output_dir, f"3_thresh_{idx}.jpg"), thresh)
    return gray, thresh

def draw_bounding_boxes(img: np.ndarray, detections: list) -> np.ndarray:
    annotated = img.copy()
    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        plate = det.get("plate", "")
        color = (0, 255, 0) if det.get("valid") else (0, 0, 255)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 3)
        cv2.putText(annotated, plate or "No Plate", (x1, max(y1-10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
    return annotated

def run_anpr_pipeline(image: np.ndarray, model_path: str, output_base_dir: str, conf_threshold: float = 0.4) -> dict:
    run_id = datetime.datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    output_dir = os.path.join(output_base_dir, run_id)
    os.makedirs(output_dir, exist_ok=True)

    model = load_yolo_model(model_path)
    ocr = load_ocr_engine()
    h, w = image.shape[:2]
    results = model.predict(image, conf=conf_threshold)
    all_plate_results = []

    for r in results:
        if r.boxes is None:
            continue
        boxes = r.boxes.xyxy.cpu().numpy()
        for i, box in enumerate(boxes):
            x1, y1, x2, y2 = map(int, box)
            # Padding: 15% horizontal, 25% vertical
            pad_x = int((x2 - x1) * 0.15)
            pad_y = int((y2 - y1) * 0.25)
            x1p = max(0, x1 - pad_x); y1p = max(0, y1 - pad_y)
            x2p = min(w, x2 + pad_x); y2p = min(h, y2 + pad_y)
            crop = image[y1p:y2p, x1p:x2p]
            if crop is None or crop.size == 0:
                continue
            crop_path = os.path.join(output_dir, f"1_crop_{i}.jpg")
            cv2.imwrite(crop_path, crop)

            gray, thresh = preprocess_plate_image(crop, output_dir, i)

            # Multi-engine OCR with two-line detection
            ocr_results = multi_engine_ocr([gray, thresh])
            
            # Group results by line index for two-line plates
            line_groups = {}
            for result in ocr_results:
                line_idx = result.get('line_index', 0)
                if line_idx not in line_groups:
                    line_groups[line_idx] = []
                line_groups[line_idx].append(result)
            
            # Extract text from each line (highest confidence per line)
            line_texts = []
            for line_idx in sorted(line_groups.keys()):
                line_results = line_groups[line_idx]
                if line_results:
                    # Get highest confidence result for this line
                    best_result = max(line_results, key=lambda x: x['confidence'])
                    if best_result['confidence'] > 0.5:
                        line_texts.append(best_result['text'])
            
            # Apply smart correction to each line text
            corrected_lines = []
            for line_text in line_texts:
                cleaned = clean(line_text)
                corrected = smart_correct(cleaned)
                corrected_lines.append(corrected)
            
            # Extract plate using two-line logic
            plate = extract_plate(corrected_lines)
            all_plate_results.append({
                "bbox": [x1, y1, x2, y2],
                "plate": plate,
                "valid": plate is not None,
                "state": get_state(plate) if plate else "Unknown",
                "district": get_district(plate) if plate else "Unknown",
                "crop_path": crop_path,
                "raw_tokens": line_texts,
            })

    annotated = draw_bounding_boxes(image, all_plate_results)
    annotated_path = os.path.join(output_dir, "annotated_result.jpg")
    cv2.imwrite(annotated_path, annotated)
    return {
        "plates": all_plate_results,
        "annotated_image": annotated,
        "annotated_image_path": annotated_path,
        "output_dir": output_dir,
    }

def run_anpr_on_video(video_path: str, model_path: str, output_base_dir: str,
                       conf_threshold: float = 0.4, frame_skip: int = 5) -> list:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    all_results = []
    seen_plates = set()
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        if frame_idx % frame_skip != 0:
            continue
        try:
            result = run_anpr_pipeline(frame, model_path, output_base_dir, conf_threshold)
            for pd in result["plates"]:
                if pd["valid"] and pd["plate"] not in seen_plates:
                    seen_plates.add(pd["plate"])
                    pd["frame_number"] = frame_idx
                    all_results.append(pd)
        except Exception as e:
            logger.warning(f"Frame {frame_idx} error: {e}")
    cap.release()
    return all_results
