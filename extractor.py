"""
extractor.py — Aadhaar card OCR pipeline using Tesseract.
Extracts: Name, Date of Birth, Aadhaar Number.
Uses OpenCV for image preprocessing and pytesseract for text recognition.

Tesseract must be installed separately:
  winget install UB-Mannheim.TesseractOCR
  (or download from https://github.com/UB-Mannheim/tesseract/wiki)
"""

import cv2
import numpy as np
import pytesseract
import base64
import re
import logging
from PIL import Image
import io

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Tesseract binary path (Windows default from UB-Mannheim installer)
# Change this path if Tesseract is installed elsewhere on your system.
# ---------------------------------------------------------------------------
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


# ---------------------------------------------------------------------------
# Image helpers
# ---------------------------------------------------------------------------

def decode_image(b64_string: str) -> np.ndarray:
    """Decode a base64-encoded image string to an OpenCV BGR NumPy array."""
    if ',' in b64_string:
        b64_string = b64_string.split(',', 1)[1]
    raw = base64.b64decode(b64_string)
    pil_img = Image.open(io.BytesIO(raw)).convert('RGB')
    img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    return img


def preprocess_image(img: np.ndarray) -> np.ndarray:
    """
    OpenCV preprocessing pipeline optimised for Tesseract:
    1. Upscale if too small (Tesseract needs ~300 DPI equivalent)
    2. Attempt perspective correction
    3. Grayscale
    4. Denoise
    5. Adaptive threshold → clean binary image Tesseract handles best
    Returns the preprocessed grayscale image.
    """
    # ── 1. Ensure minimum width of 1000px for Tesseract accuracy ───
    min_width = 1000
    if img.shape[1] < min_width:
        scale = min_width / img.shape[1]
        img = cv2.resize(img, (min_width, int(img.shape[0] * scale)),
                         interpolation=cv2.INTER_CUBIC)

    # ── 2. Perspective warp attempt ──────────────────────────────────
    gray_for_warp = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    warped = _try_perspective_warp(img, gray_for_warp)
    if warped is not None:
        img = warped

    # ── 3. Grayscale ─────────────────────────────────────────────────
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # ── 4. Denoise ───────────────────────────────────────────────────
    denoised = cv2.fastNlMeansDenoising(gray, h=10)

    # ── 5. Adaptive threshold → high-contrast binary for Tesseract ──
    binary = cv2.adaptiveThreshold(
        denoised, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 10
    )

    # ── 6. Mild dilation to thicken thin strokes ─────────────────────
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
    processed = cv2.dilate(binary, kernel, iterations=1)

    return processed


def _try_perspective_warp(colour_img: np.ndarray, gray: np.ndarray):
    """Detect the card boundary and apply a perspective warp. Returns warped
    image or None if no suitable contour is found."""
    try:
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edged = cv2.Canny(blurred, 75, 200)
        contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        for c in contours[:5]:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                area = cv2.contourArea(c)
                img_area = colour_img.shape[0] * colour_img.shape[1]
                if area / img_area < 0.20:
                    continue
                pts = approx.reshape(4, 2).astype(np.float32)
                return _four_point_transform(colour_img, pts)
    except Exception as exc:
        logger.debug("Perspective warp failed: %s", exc)
    return None


def _order_points(pts: np.ndarray) -> np.ndarray:
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def _four_point_transform(image: np.ndarray, pts: np.ndarray) -> np.ndarray:
    rect = _order_points(pts)
    tl, tr, br, bl = rect
    maxW = max(int(np.linalg.norm(br - bl)), int(np.linalg.norm(tr - tl)))
    maxH = max(int(np.linalg.norm(tr - br)), int(np.linalg.norm(tl - bl)))
    dst = np.array([[0, 0], [maxW - 1, 0], [maxW - 1, maxH - 1], [0, maxH - 1]],
                   dtype=np.float32)
    M = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, M, (maxW, maxH))


# ---------------------------------------------------------------------------
# OCR — Tesseract
# ---------------------------------------------------------------------------

# Tesseract config:
#   --oem 3  → LSTM engine (best accuracy)
#   --psm 6  → Assume a single uniform block of text (good for printed cards)
_TESS_CONFIG = r'--oem 3 --psm 6'


def run_ocr(processed_img: np.ndarray) -> list:
    """
    Run Tesseract on the preprocessed image.
    Returns a list of dicts: {text, confidence}.
    Filters out empty strings and very low-confidence tokens (conf < 20).
    """
    try:
        data = pytesseract.image_to_data(
            processed_img,
            lang='eng',
            config=_TESS_CONFIG,
            output_type=pytesseract.Output.DICT
        )
    except pytesseract.TesseractNotFoundError:
        raise RuntimeError(
            "Tesseract not found. Please install it:\n"
            "  winget install UB-Mannheim.TesseractOCR\n"
            "Then restart the Flask server."
        )

    formatted = []
    for i, text in enumerate(data['text']):
        text = text.strip()
        conf_raw = int(data['conf'][i])
        if not text or conf_raw < 20:
            continue
        formatted.append({
            'text': text,
            'confidence': round(conf_raw / 100.0, 3),
        })
    return formatted


# ---------------------------------------------------------------------------
# Aadhaar-specific field parser
# ---------------------------------------------------------------------------

_BOILERPLATE = {
    'government of india', 'govt of india', 'aadhaar', 'uidai',
    'unique identification authority of india',
    'male', 'female', 'transgender',
    'help', 'meri pehchan', 'mera aadhaar',
    'dob', 'date of birth', 'year of birth', 'of birth', 'date',
    'address', 'enrolment', 'enrollment', 'vid', 'virtual id',
    'download', 'digitally signed',
}
_DATE_DIGITS = re.compile(r'\d')
_DEVANAGARI  = re.compile(r'[\u0900-\u097F]')


def _fix_ocr_digits(text: str) -> str:
    """Fix common Tesseract digit/letter confusions in numeric strings.
    Replace O→0, l/I→1, S→5 when surrounded by digits."""
    # First normalise common look-alike characters in digit sequences
    s = re.sub(r'(?<=[0-9 ])[Oo](?=[0-9 ])', '0', text)
    s = re.sub(r'(?<=[0-9 ])[Il](?=[0-9 ])', '1', s)
    s = re.sub(r'(?<=[0-9 ])[Ss](?=[0-9 ])', '5', s)
    s = re.sub(r'(?<=[0-9 ])[Bb](?=[0-9 ])', '8', s)
    return s


def parse_fields(ocr_results: list) -> dict:
    """
    Parse Tesseract OCR tokens into structured Aadhaar fields:
      - name           : cardholder's English name
      - dob            : date of birth (DD/MM/YYYY)
      - aadhaar_number : 12-digit Aadhaar number formatted XXXX XXXX XXXX

    Each value is a dict: {value, confidence, found}.
    """
    lines  = [(r['text'], r['confidence']) for r in ocr_results]
    full_text = ' '.join(t for t, _ in lines)

    # Apply digit-fix to the full text for number detection
    fixed_text = _fix_ocr_digits(full_text)

    fields = {
        'name':           {'value': '', 'confidence': 0.0, 'found': False},
        'dob':            {'value': '', 'confidence': 0.0, 'found': False},
        'aadhaar_number': {'value': '', 'confidence': 0.0, 'found': False},
    }

    # ── 1. Aadhaar Number ─────────────────────────────────────────────
    # Always 12 digits, often printed as "XXXX XXXX XXXX".
    aadhaar_pats = [
        re.compile(r'\b(\d{4}[ \-]\d{4}[ \-]\d{4})\b'),
        re.compile(r'\b(\d{12})\b'),
    ]
    for pat in aadhaar_pats:
        m = pat.search(fixed_text)
        if m:
            for text, conf in lines:
                fixed_line = _fix_ocr_digits(text)
                if pat.search(fixed_line):
                    digits = re.sub(r'[\s\-]', '', m.group(1))
                    fields['aadhaar_number'] = {
                        'value': f'{digits[0:4]} {digits[4:8]} {digits[8:12]}',
                        'confidence': conf,
                        'found': True,
                    }
                    break
            if fields['aadhaar_number']['found']:
                break

    # ── 2. Date of Birth ──────────────────────────────────────────────
    dob_pats = [
        re.compile(
            r'(?:dob|date\s+of\s+birth|DOB)\s*[:\-]?\s*(\d{2}[\/\-]\d{2}[\/\-]\d{2,4})',
            re.IGNORECASE
        ),
        re.compile(r'\b(\d{2}[\/\-]\d{2}[\/\-]\d{4})\b'),
        re.compile(r'\b(\d{2}[\/\-]\d{2}[\/\-]\d{2})\b'),
        re.compile(r'(?:yob|year\s*of\s*birth)\s*[:\-]?\s*(\d{4})', re.IGNORECASE),
    ]
    for pat in dob_pats:
        m = pat.search(full_text)
        if m:
            for text, conf in lines:
                if pat.search(text):
                    fields['dob'] = {
                        'value': m.group(1),
                        'confidence': conf,
                        'found': True,
                    }
                    break
            if fields['dob']['found']:
                break

    # ── 3. Name ───────────────────────────────────────────────────────
    # Priority 1: explicit "Name:" label
    name_label_pat = re.compile(r'(?:^|\s)name\s*[:\-]\s*(.+)', re.IGNORECASE)
    for text, conf in lines:
        m = name_label_pat.search(text)
        if m:
            candidate = m.group(1).strip()
            if len(candidate) >= 3 and not _DATE_DIGITS.search(candidate):
                fields['name'] = {
                    'value': candidate.title(),
                    'confidence': conf,
                    'found': True,
                }
                break

    # Priority 2: longest Title Case English word-sequence with no digits
    if not fields['name']['found']:
        candidates = []
        for text, conf in lines:
            clean = text.strip()
            if _DATE_DIGITS.search(clean):
                continue
            if _DEVANAGARI.search(clean):
                continue
            if len(clean) < 3 or len(clean) > 50:
                continue
            lower = clean.lower()
            if lower in _BOILERPLATE or any(bp in lower for bp in _BOILERPLATE):
                continue
            if clean.istitle() or clean.isupper():
                candidates.append((clean, conf))

        if candidates:
            candidates.sort(key=lambda x: x[1], reverse=True)
            best = candidates[0]
            fields['name'] = {
                'value': best[0].title(),
                'confidence': best[1],
                'found': True,
            }

    # Attach raw text for server-side debug (not shown in UI)
    fields['raw_text'] = full_text
    return fields


# ---------------------------------------------------------------------------
# Overall confidence assessment (unchanged)
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = ['name', 'dob', 'aadhaar_number']


def compute_overall_confidence(fields: dict) -> dict:
    found_confs = []
    missing = []
    for key in REQUIRED_FIELDS:
        f = fields.get(key, {})
        if isinstance(f, dict) and f.get('found'):
            found_confs.append(float(f['confidence']))
        else:
            missing.append(key)

    overall = round(sum(found_confs) / len(REQUIRED_FIELDS), 3) if found_confs else 0.0
    quality = 'high' if overall >= 0.65 else ('medium' if overall >= 0.35 else 'low')

    return {
        'overall_confidence': overall,
        'extraction_quality': quality,
        'missing_fields': missing,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_from_image(b64_string: str) -> dict:
    """
    Full pipeline entry point.
    Accepts a base64-encoded image, returns a structured result dict.
    """
    img = decode_image(b64_string)
    processed = preprocess_image(img)
    ocr_results = run_ocr(processed)
    fields = parse_fields(ocr_results)
    summary = compute_overall_confidence(fields)
    return {
        'fields': fields,
        'summary': summary,
        'ocr_result_count': len(ocr_results),
    }
