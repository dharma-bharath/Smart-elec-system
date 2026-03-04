"""
face_recognizer.py — InsightFace buffalo_l face recognition pipeline.

Flow:
  1. Load FaceAnalysis(name='buffalo_l') — singleton, downloads model on first run (~300MB)
  2. At startup, open each voter's id_card.jpg, detect the face embedded in the card,
     encode it as a 512-dim embedding (the reference).
  3. On each /capture POST, extract the query embedding from the live camera face.
  4. Compare query vs all reference embeddings via cosine similarity.
  5. Return the best-matching voter if similarity >= MATCH_THRESHOLD.

Voter database structure:
  data/voters/<voter_id>/
      id_card.jpg     ← scan/photo of the ID card (face detected from here + shown in UI)
      details.json    ← { name, dob, aadhaar_number, voter_id, ... }
"""

import cv2
import numpy as np
import base64
import json
import logging
import os

from PIL import Image
import io

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_ROOT = os.path.dirname(__file__)
DATA_DIR = os.path.join(_ROOT, 'data', 'voters')

# ---------------------------------------------------------------------------
# Cosine similarity threshold — tune between 0.3 (lenient) and 0.5 (strict)
# buffalo_l typically yields >0.4 for same person, <0.3 for different people.
# ---------------------------------------------------------------------------
MATCH_THRESHOLD = 0.35

# ---------------------------------------------------------------------------
# Custom InsightFace Pipeline (bypassing broken v0.2.1 FaceAnalysis)
# ---------------------------------------------------------------------------

class CustomFaceAnalysis:
    """
    A lightweight replacement for insightface.app.FaceAnalysis.
    insightface 0.2.1 has buggy model routing that crashes on newer ONNX
    files. This class manually loads the 2 models we need: SCRFD (detection)
    and ArcFace (recognition).
    """
    def __init__(self, models_dir):
        from insightface.model_zoo import SCRFD, ArcFaceONNX
        
        det_file = os.path.join(models_dir, 'det_10g.onnx')
        rec_file = os.path.join(models_dir, 'w600k_r50.onnx')
        
        if not os.path.exists(det_file) or not os.path.exists(rec_file):
            raise RuntimeError(
                f"Missing ONNX models. Please place det_10g.onnx and w600k_r50.onnx "
                f"inside {models_dir}"
            )
            
        self.det_model = SCRFD(model_file=det_file)
        self.rec_model = ArcFaceONNX(model_file=rec_file)

    def prepare(self, ctx_id=-1, det_size=(640, 640)):
        self.det_model.prepare(ctx_id, input_size=det_size)
        self.rec_model.prepare(ctx_id)

    def get(self, img):
        """Detect faces and extract embeddings. Returns a list of objects."""
        bboxes, kpss = self.det_model.detect(img, max_num=0, metric='default')
        if bboxes.shape[0] == 0:
            return []
            
        from insightface.utils import face_align
        
        faces = []
        class DummyFace:
            pass
            
        for i in range(bboxes.shape[0]):
            bbox = bboxes[i, 0:4]
            det_score = bboxes[i, 4]
            kps = kpss[i] if kpss is not None else None
            
            face = DummyFace()
            face.bbox = bbox
            face.det_score = det_score
            face.kps = kps
            
            if kps is not None:
                aimg = face_align.norm_crop(img, landmark=kps)
                face.embedding = self.rec_model.get_feat(aimg).flatten()
            else:
                face.embedding = None
                
            faces.append(face)
        return faces


_face_app = None

def get_face_app():
    """Lazy-load our custom FaceAnalysis app (singleton)."""
    global _face_app
    if _face_app is None:
        try:
            import insightface  # noqa
        except ImportError:
            raise RuntimeError(
                "insightface is not installed. Run:\n"
                "  pip install insightface onnxruntime"
            )
            
        logger.info("Loading InsightFace buffalo_l models...")
        models_dir = os.path.join(_ROOT, 'models', 'buffalo_l')
        os.makedirs(models_dir, exist_ok=True)
        
        # Use our custom wrapper instead of insightface.app.FaceAnalysis
        _face_app = CustomFaceAnalysis(models_dir)
        _face_app.prepare(ctx_id=-1, det_size=(640, 640))
        logger.info("InsightFace buffalo_l models ready.")
        
    return _face_app


# ---------------------------------------------------------------------------
# Voter database (loaded once, cached in memory)
# ---------------------------------------------------------------------------
_voter_db = None   # dict: voter_id → {details, embedding, id_card_path}


def load_voter_database(force_reload=False):
    """
    Load all enrolled voter ID card images, detect the face embedded in each
    card, encode it as a 512-dim embedding, and cache everything in memory.
    Returns: dict of voter records.
    """
    global _voter_db
    if _voter_db is not None and not force_reload:
        return _voter_db

    _voter_db = {}
    app = get_face_app()

    if not os.path.isdir(DATA_DIR):
        logger.warning("Voter data directory not found: %s", DATA_DIR)
        return _voter_db

    for voter_id in sorted(os.listdir(DATA_DIR)):
        voter_dir = os.path.join(DATA_DIR, voter_id)
        if not os.path.isdir(voter_dir):
            continue

        details_path = os.path.join(voter_dir, 'details.json')
        id_card_path = os.path.join(voter_dir, 'id_card.jpg')

        if not os.path.exists(details_path):
            logger.warning("Skipping %s — missing details.json", voter_id)
            continue
        if not os.path.exists(id_card_path):
            logger.warning(
                "Skipping %s — missing id_card.jpg "
                "(place the voter's ID card image here)", voter_id
            )
            continue

        # Load details
        with open(details_path, 'r', encoding='utf-8') as f:
            details = json.load(f)

        # ── Extract the face embedded inside the ID card image ────────
        # ID cards (Aadhaar, Voter ID, etc.) contain a passport-style
        # photo. InsightFace detects ALL faces in the card image and we
        # pick the one with the highest detection confidence as the
        # cardholder's reference face.
        card_img = cv2.imread(id_card_path)
        if card_img is None:
            logger.warning("Could not read ID card image: %s", id_card_path)
            continue

        faces = app.get(card_img)
        if not faces:
            logger.warning(
                "No face detected in ID card image: %s — "
                "ensure the card has a visible passport-style photo.", id_card_path
            )
            continue

        # Use the highest-confidence detected face as the reference
        ref_face = max(faces, key=lambda x: float(x.det_score))

        _voter_db[voter_id] = {
            'details':      details,
            'embedding':    ref_face.embedding,   # 512-dim reference vector
            'id_card_path': id_card_path,         # shown in the preview page
        }
        logger.info(
            "Enrolled voter: %s — %s (face from ID card, det_score=%.2f)",
            voter_id, details.get('name', '?'), float(ref_face.det_score)
        )

    logger.info("Voter database ready: %d enrolled voter(s).", len(_voter_db))
    return _voter_db


def update_voter_status(voter_id: str, has_voted: bool):
    """
    Update the has_voted status of a voter both in memory and on disk.
    """
    global _voter_db
    if _voter_db is None or voter_id not in _voter_db:
        return False
        
    # Update memory
    _voter_db[voter_id]['details']['has_voted'] = has_voted
    
    # Update disk
    details_path = os.path.join(DATA_DIR, voter_id, 'details.json')
    if os.path.exists(details_path):
        try:
            with open(details_path, 'r', encoding='utf-8') as f:
                disk_details = json.load(f)
            disk_details['has_voted'] = has_voted
            with open(details_path, 'w', encoding='utf-8') as f:
                json.dump(disk_details, f, indent=4)
            return True
        except Exception as e:
            logger.error("Failed to update details.json for %s: %s", voter_id, e)
    return False



# ---------------------------------------------------------------------------
# Image helpers
# ---------------------------------------------------------------------------

def decode_image(b64_string: str) -> np.ndarray:
    """Decode a base64 data-URL to an OpenCV BGR image."""
    if ',' in b64_string:
        b64_string = b64_string.split(',', 1)[1]
    raw = base64.b64decode(b64_string)
    pil_img = Image.open(io.BytesIO(raw)).convert('RGB')
    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)


def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def _id_card_to_b64(path) -> str | None:
    """Read an ID card image from disk and return as base64 data-URL."""
    if not path:
        return None
    try:
        with open(path, 'rb') as f:
            encoded = base64.b64encode(f.read()).decode()
        return f'data:image/jpeg;base64,{encoded}'
    except Exception as exc:
        logger.debug("Could not load id_card image: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def identify_voter(b64_string: str) -> dict:
    """
    Main entry point.
    Given a webcam frame (base64 JPEG), find the best-matching enrolled voter.

    Returns a dict with:
      success        : bool
      error          : str (if success=False)
      voter_id       : str
      similarity     : float (0-1)
      match_pct      : float (percentage)
      details        : dict (name, dob, aadhaar_number, ...)
      id_card_b64    : str | None (base64 image data-URL)
    """
    app = get_face_app()
    voter_db = load_voter_database()

    img = decode_image(b64_string)

    # ── Step 1: detect face(s) in the query frame ──────────────────────
    faces = app.get(img)
    if not faces:
        return {
            'success': False,
            'error': 'No face detected — please look directly at the camera and try again.',
        }

    # Use the most prominent face (best detection score)
    query_face = max(faces, key=lambda x: float(x.det_score))
    query_emb  = query_face.embedding

    if not voter_db:
        return {
            'success': False,
            'error': (
                'No voters enrolled. '
                'Add id_card.jpg and details.json to data/voters/<voter_id>/ and restart.'
            ),
        }

    # ── Step 2: compare against all enrolled voters ────────────────────
    best_id  = None
    best_sim = -1.0

    for voter_id, record in voter_db.items():
        sim = _cosine_sim(query_emb, record['embedding'])
        if sim > best_sim:
            best_sim = sim
            best_id  = voter_id

    # ── Step 3: threshold check ────────────────────────────────────────
    if best_sim < MATCH_THRESHOLD:
        return {
            'success':    False,
            'similarity': round(best_sim, 4),
            'match_pct':  round(best_sim * 100, 1),
            'error': (
                f'Face not recognised (similarity: {best_sim:.0%}). '
                'Please re-try or contact the election officer.'
            ),
        }

    # ── Step 4: match found ────────────────────────────────────────────
    matched = voter_db[best_id]
    
    return {
        'success':      True,
        'voter_id':     best_id,
        'similarity':   round(best_sim, 4),
        'match_pct':    round(best_sim * 100, 1),
        'details':      matched['details'],
        'id_card_path': matched['id_card_path'],
    }
