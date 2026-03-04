# SmartGov: AI-Powered Biometric Election Identity Portal

SmartGov is a secure, intelligent web application prototype that modernizes the electoral process by replacing manual identity verification with an automated multi-layer authentication pipeline. It combines deep-learning facial recognition, challenge-based liveness detection, and SMS OTP verification to ensure only the correct, physically present voter can cast a ballot — while providing election officials with a real-time management dashboard.

---

## Features at a Glance

| Layer | Technology | Purpose |
|---|---|---|
| Face Detection | SCRFD (`det_10g.onnx`) | Locate and crop the voter's face from webcam frame |
| Face Recognition | ArcFace ResNet-50 (`w600k_r50.onnx`) | Extract 512-dim embedding, match against enrolled voters |
| Liveness Detection | MediaPipe Face Mesh (browser) | Challenge-response anti-spoofing (blink, head turn, smile, nod) |
| Frame Quality | Laplacian + luminance analysis | Reject blurry or dark frames before submission |
| Secondary Auth | Twilio SMS OTP | Confirm physical presence with registered mobile device |
| Ballot | Dynamic JSON-backed form | Configurable party/candidate list, single-vote enforcement |
| Admin Dashboard | Flask + Chart.js | CRUD ballot management, live tally, election lifecycle control |
| Multilingual UI | Custom i18n module | English, Tamil, Hindi, Telugu |

---

## Voter Flow

### Step 1 — Frame Quality Check

The webcam feed starts immediately. The client-side module (`camera.js`) evaluates every captured frame in real time against three quality gates before issuing any challenge:

- **Brightness:** Luminance mean must exceed 160 — ensures adequate lighting.
- **Sharpness:** Laplacian gradient variance must exceed 600 — rejects blurry or out-of-focus frames.
- **Face Detection:** A face must be detected in the frame.

A color-coded quality strip provides live visual feedback. All three gates must pass before proceeding.

### Step 2 — Liveness Challenge

Once a face is detected, the system issues a random challenge from:

| Challenge | Instruction shown |
|---|---|
| BLINK | "Blink your eyes" |
| TURN_LEFT | "Turn your head to the LEFT" |
| TURN_RIGHT | "Turn your head to the RIGHT" |
| SMILE | "Give a big smile" |
| NOD | "Nod your head once" |

MediaPipe Face Mesh tracks **468 facial landmarks** in real time in the browser. Each challenge uses specific landmark groups to detect the gesture (eye aspect ratio for blink, nose offset for head turns, mouth ratio for smile, vertical displacement for nod). The voter has **8 seconds** to complete the challenge. If the countdown expires, a new challenge is automatically issued. This prevents spoofing by static photographs or video replay attacks.

### Step 3 — Biometric Matching

After the liveness challenge is passed, the confirmed frame is submitted to the Flask backend as a Base64-encoded JPEG. The backend pipeline:

1. **SCRFD** detects and crops the face region (highest-confidence detection selected).
2. **ArcFace** extracts a 512-dimensional normalized embedding from the cropped face.
3. The embedding is compared via **cosine similarity** against all pre-enrolled voter embeddings loaded in memory.
4. If the best match score exceeds the threshold (default `0.35`), the voter is identified.

### Step 4 — Identity Preview

The matched voter's details are loaded into a secure, HTTP-only Flask session. The voter sees a preview screen showing their Name, Date of Birth, Aadhaar number, Constituency, and masked phone number (last 4 digits only). The enrolled reference ID card image is displayed alongside for visual confirmation.

### Step 5 — OTP Verification

A 6-digit OTP is sent via Twilio SMS to the voter's registered phone number. The voter must submit the correct OTP within:

- **5-minute expiry window**
- **3 allowed attempts** — session locked on exceeded attempts
- **60-second resend cooldown**

> **Prototype note:** In development/testing, the OTP is simulated with the fixed code `999999` to avoid Twilio API calls.

### Step 6 — Digital Ballot

Upon successful OTP verification, the voter accesses the dynamically generated ballot. Party and candidate options are loaded from `data/parties.json` at render time. The voter selects one option and submits.

### Step 7 — Vote Submission and Session Purge

On submission, the backend:

1. Validates the active authenticated session.
2. Writes a structured JSON vote record to `data/votes/`.
3. Sets `has_voted: true` on the voter's `details.json`.
4. Calls `session.clear()` — immediately destroys all identity data from server memory.

The identity-to-vote linkage exists only within the transient server session and is destroyed at this point. The persisted vote file contains only: ISO timestamp, voter ID reference, and selected party name — no biometric data, contact details, or session tokens.

---

## Admin Dashboard

Accessible at `/admin` with credentials configured in `.env`.

| Feature | Description |
|---|---|
| Voter List | Paginated table of all enrolled voters: ID, name, Aadhaar, constituency, vote status |
| CSV Export | Export voter list to CSV for audit trails |
| Party Management | Add, edit, or delete parties and candidates (CRUD); changes reflected on ballot instantly |
| Live Vote Tally | Real-time bar chart (Chart.js) sorted by vote count; auto-refreshes via AJAX |
| Election Control | Open or close voting (blocks voter access when closed) |
| Election Reset | Archives current votes with timestamp backup; resets all `has_voted` flags for new cycle |

---

## Project Structure

```
SmartGov/
├── app.py                    # Flask application — all routes, session logic, vote recording
├── face_recognizer.py        # InsightFace pipeline — SCRFD detection + ArcFace matching
├── extractor.py              # Tesseract OCR pipeline for ID card text (not active in main flow)
│
├── templates/
│   ├── base.html             # Master template — navbar, footer, dark/light theme toggle, i18n
│   ├── index.html            # Landing page with election status
│   ├── capture.html          # Webcam capture + liveness challenge UI
│   ├── preview.html          # Identity confirmation screen
│   ├── otp.html              # OTP entry form
│   ├── voting.html           # Digital ballot
│   ├── confirmed.html        # Vote confirmation page
│   ├── admin_login.html      # Admin login screen
│   └── admin.html            # Admin dashboard
│
├── static/
│   ├── js/
│   │   ├── camera.js         # Webcam capture, MediaPipe liveness, frame quality assessment
│   │   └── i18n.js           # Multilingual UI strings (EN, TA, HI, TE)
│   └── css/
│       └── style.css         # Custom styles, dark/light themes, responsive layout
│
├── models/
│   └── buffalo_l/
│       ├── det_10g.onnx      # SCRFD face detector
│       ├── w600k_r50.onnx    # ArcFace ResNet-50 recognition model
│       └── ...               # Additional InsightFace models
│
├── data/
│   ├── voters/
│   │   └── <voter_id>/
│   │       ├── details.json  # Name, DOB, Aadhaar, phone, constituency, has_voted flag
│   │       └── id_card.jpg   # Reference face image for enrollment
│   ├── parties.json          # Active ballot slate (party name + candidate name)
│   ├── config.json           # Election open/closed status
│   ├── votes/                # Current election vote records (one JSON file per vote)
│   └── votes_archive/        # Timestamped backups of past election cycles
│
├── .env                      # Environment variables (secrets — do not commit)
├── .env.example              # Template for .env
└── requirements.txt          # Python dependencies
```

---

## Setup and Installation

### Prerequisites

- Python 3.12+
- A USB webcam
- A [Twilio](https://www.twilio.com) account (for live SMS OTP; not required for prototype mode)

### 1. Clone and create virtual environment

```bash
git clone <repository-url>
cd SmartGov
python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```env
SECRET_KEY=your-random-secret-key
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-secure-password
```

> For prototype/testing mode without Twilio, the OTP falls back to `999999` automatically.

### 4. Enroll voters

Create a folder for each voter under `data/voters/<voter_id>/` containing:

- `id_card.jpg` — a clear photo of the voter's face
- `details.json` — voter metadata in this format:

```json
{
  "voter_id": "VOTER001",
  "name": "Full Name",
  "dob": "01-01-1990",
  "aadhaar": "XXXX XXXX XXXX",
  "phone": "+91XXXXXXXXXX",
  "constituency": "Constituency Name",
  "has_voted": false
}
```

### 5. Run the application

```bash
python app.py
```

Open your browser at `http://127.0.0.1:5000`.

---

## Configuration

### Biometric Threshold

The cosine similarity threshold is set in `face_recognizer.py`. The default is `0.35`.

- Lower values (e.g., `0.30`) — more lenient; better for varied lighting conditions.
- Higher values (e.g., `0.50`) — stricter; use in controlled, well-lit environments.

### Election Status

Toggle voting open or closed from the Admin Dashboard under **Election Control**, or edit `data/config.json` directly:

```json
{ "election_open": true }
```

---

## Security Design

### Multi-Layer Authentication

```
Webcam Frame
    ↓
Frame Quality Gate (brightness + sharpness)
    ↓
Liveness Challenge (MediaPipe Face Mesh — gesture verification)
    ↓
SCRFD Face Detection → ArcFace Embedding (512-dim)
    ↓
Cosine Similarity Match vs. Enrolled Voter Database
    ↓
Identity Preview Confirmation
    ↓
SMS OTP Verification (6-digit, 5-min expiry, 3 attempts)
    ↓
Ballot Access Granted
    ↓
Vote Submitted → session.clear() → has_voted = true
```

### Double-Vote Prevention

Two independent mechanisms enforce single-vote-per-citizen:

1. **`has_voted` flag:** Set in the voter's `details.json` at vote submission. All future authentication attempts for that voter ID are rejected before biometric matching begins.
2. **Session purge:** `session.clear()` is called immediately on vote submission, destroying the identity-to-vote linkage in server memory.

### Vote Record Privacy

Persisted vote files contain only: timestamp, voter ID reference, and selected party. No biometric embeddings, phone numbers, Aadhaar numbers, or session tokens are written to the vote ledger.

---

## Multilingual Support

The voter portal supports four languages switchable from the UI:

| Code | Language |
|---|---|
| `en` | English |
| `ta` | Tamil |
| `hi` | Hindi |
| `te` | Telugu |

Language switching is handled entirely client-side by `i18n.js` — no page reload required.

---

## Production Considerations

This prototype demonstrates the core authentication and ballot-casting flow. A production deployment would require:

- **Centralized database:** Replace JSON files with an encrypted, distributed government database (e.g., UIDAI/Aadhaar integration via secure API).
- **Hardware Security Modules (HSM):** Encrypt vote records at rest; prevent administrator tampering of the ballot ledger.
- **Blind signatures / Zero-knowledge proofs:** Cryptographically decouple voter identity from ballot choice in the final ledger.
- **Enterprise SMS gateway:** Replace Twilio test credentials with a government-mandated carrier with anti-interception measures and strict rate limiting.
- **HTTPS / TLS:** All traffic must be served over HTTPS in production. Never deploy over plain HTTP.
- **Formal security audit:** Full penetration testing and OWASP review of the authentication pipeline before any civic deployment.

---

## Dependencies

| Package | Purpose |
|---|---|
| `flask` | Web framework, routing, session management |
| `opencv-python` | Frame decoding and image processing |
| `insightface` | SCRFD face detection + ArcFace recognition |
| `onnxruntime` | CPU-based ONNX model inference |
| `numpy` | Numerical operations, embedding math |
| `Pillow` | Image format conversion |
| `twilio` | SMS OTP delivery |
| `python-dotenv` | Environment variable loading from `.env` |
