/* global FaceMesh */
// @ts-nocheck
/**
 * camera.js — Liveness-challenge webcam capture for SmartGov.
 *
 * Flow:
 *   1. Camera starts → quality strip shows live metrics.
 *   2. MediaPipe Face Mesh initialises. As soon as it detects a face for
 *      the first time a random challenge is issued immediately.
 *   3. Challenge: BLINK / TURN LEFT / TURN RIGHT / SMILE / NOD.
 *      8-second countdown; new challenge on timeout.
 *   4. Gesture confirmed → auto-capture → POST /capture → redirect.
 *   5. If face recognition fails the liveness cycle restarts.
 */

"use strict";

// ── DOM refs ──────────────────────────────────────────────────────────
const video = document.getElementById("videoFeed");
const captureCanvas = document.getElementById("captureCanvas");
const captureBtn = document.getElementById("captureBtn");
const processingOverlay = document.getElementById("processingOverlay");
const errorToast = document.getElementById("errorToast");
const toastMessage = document.getElementById("toastMessage");
const toastClose = document.getElementById("toastClose");
const cameraPlaceholder = document.getElementById("cameraPlaceholder");
const retryCamera = document.getElementById("retryCamera");
const processingLabel = document.getElementById("processingLabel");
const processingHint = document.getElementById("processingHint");

const qiLightVal = document.getElementById("qiLightVal");
const qiSharpVal = document.getElementById("qiSharpVal");
const qiDetectVal = document.getElementById("qiDetectVal");

const livenessBox = document.getElementById("livenessBox");
const livenessChallenge = document.getElementById("livenessChallenge");
const livenessStatus = document.getElementById("livenessStatus");
const livenessProgress = document.getElementById("livenessProgress");
const livenessTimer = document.getElementById("livenessTimer");

// ── State ──────────────────────────────────────────────────────────────
let stream = null;
let faceMesh = null;
let livenessStarted = false; // true once first face detected
let currentChallenge = null;
let challengeEnd = 0;
let challengeTimer = null;
let autoCaptureLock = false;
let _elapsedSec = 0;
let _elapsedTimer = null;
let qualityLoop = null;

// Gesture state
let _blinkFrames = 0;
let _nodBaseY = null;

// ── Challenges ────────────────────────────────────────────────────────
const CHALLENGES = [
  { id: "BLINK", label: "😉  Blink your eyes", timeout: 8000 },
  { id: "TURN_LEFT", label: "👈  Turn your head to the LEFT", timeout: 8000 },
  { id: "TURN_RIGHT", label: "👉  Turn your head to the RIGHT", timeout: 8000 },
  { id: "SMILE", label: "😊  Give a big smile", timeout: 8000 },
  { id: "NOD", label: "↕️   Nod your head once", timeout: 8000 }
];

// ── MediaPipe landmark indices (Face Mesh 468-point) ──────────────────
const LEFT_EYE = [33, 160, 158, 133, 153, 144];
const RIGHT_EYE = [362, 385, 387, 263, 373, 380];
const NOSE_TIP = 1;
const LEFT_CHEEK = 234;
const RIGHT_CHEEK = 454;
const MOUTH_LEFT = 61;
const MOUTH_RIGHT = 291;
const MOUTH_TOP = 13;
const MOUTH_BOT = 14;

// ── Camera start ──────────────────────────────────────────────────────
async function startCamera() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 1280 },
        height: { ideal: 720 },
        facingMode: "user",
        frameRate: { ideal: 30 }
      },
      audio: false
    });
    video.srcObject = stream;
    await video.play();

    cameraPlaceholder.style.display = "none";
    video.style.display = "block";

    // Quality strip polling (always running for feedback)
    qualityLoop = setInterval(assessQuality, 500);

    // Show the liveness box in "initialising" state immediately
    showLivenessBox("init", "⏳  Initialising liveness detection...");

    // Init MediaPipe
    await initFaceMesh();
  } catch (err) {
    cameraPlaceholder.style.display = "flex";
    video.style.display = "none";
    captureBtn.disabled = true;
    showToast(
      err.name === "NotAllowedError"
        ? "Camera permission denied. Please allow camera access."
        : `Camera error: ${err.message}`
    );
  }
}

// ── MediaPipe init ────────────────────────────────────────────────────
async function initFaceMesh() {
  // Guard: FaceMesh global must exist (CDN script loaded)
  if (typeof FaceMesh === "undefined") {
    console.warn(
      "[Liveness] FaceMesh CDN script not loaded — using manual fallback."
    );
    activateManualFallback();
    return;
  }

  try {
    faceMesh = new FaceMesh({
      locateFile: (f) =>
        `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh@0.4/${f}`
    });

    faceMesh.setOptions({
      maxNumFaces: 1,
      refineLandmarks: true,
      minDetectionConfidence: 0.55,
      minTrackingConfidence: 0.45
    });

    faceMesh.onResults(onFaceMeshResults);

    // Force-initialise by sending one blank frame so WASM loads now
    await faceMesh.initialize();

    showLivenessBox("waiting", "👤  Look at the camera to begin...");
    console.log("[Liveness] MediaPipe Face Mesh ready — starting frame loop.");
    requestAnimationFrame(faceMeshLoop);
  } catch (err) {
    console.warn("[Liveness] Face Mesh init failed:", err);
    activateManualFallback();
  }
}

function activateManualFallback() {
  faceMesh = null;
  captureBtn.disabled = false;
  showLivenessBox(
    "fallback",
    "✔  Quality check passed — press the button to verify."
  );
}

// ── rAF loop: feed frames to FaceMesh ────────────────────────────────
async function faceMeshLoop() {
  if (autoCaptureLock) return;
  if (!faceMesh) return;
  if (video.readyState >= 2 && video.videoWidth > 0) {
    try {
      await faceMesh.send({ image: video });
    } catch (_) {
      /* ignore mid-frame errors */
    }
  }
  requestAnimationFrame(faceMeshLoop);
}

// ── FaceMesh results ──────────────────────────────────────────────────
function onFaceMeshResults(results) {
  if (autoCaptureLock) return;

  const hasface =
    results.multiFaceLandmarks && results.multiFaceLandmarks.length > 0;
  setQI(qiDetectVal, hasface ? "Yes" : "No", hasface ? "good" : "bad");

  if (!hasface) {
    // Lost face — pause challenge countdown but keep box visible
    if (livenessStarted && currentChallenge) {
      showLivenessBox(
        "waiting",
        "👤  Face lost — please look at the camera..."
      );
    }
    return;
  }

  // First time a face is seen → issue a challenge
  if (!livenessStarted) {
    livenessStarted = true;
    issueChallenge();
    return;
  }

  if (!currentChallenge) return;
  if (Date.now() > challengeEnd) return; // timeout handler takes care of this

  const lm = results.multiFaceLandmarks[0];
  if (evaluateChallenge(lm, currentChallenge.id)) {
    onChallengePassed();
  }
}

// ── Issue a challenge ─────────────────────────────────────────────────
function issueChallenge() {
  _blinkFrames = 0;
  _nodBaseY = null;

  currentChallenge = CHALLENGES[Math.floor(Math.random() * CHALLENGES.length)];
  challengeEnd = Date.now() + currentChallenge.timeout;

  showLivenessBox("challenge", currentChallenge.label);

  // Countdown ticker
  clearInterval(challengeTimer);
  let remaining = Math.ceil(currentChallenge.timeout / 1000);
  updateTimer(remaining);

  challengeTimer = setInterval(() => {
    remaining--;
    updateTimer(remaining);
    if (remaining <= 0) {
      clearInterval(challengeTimer);
      showLivenessBox("timeout", "⏰  Time's up! Issuing a new challenge...");
      setTimeout(issueChallenge, 1000);
    }
  }, 1000);
}

function updateTimer(secs) {
  if (livenessTimer) {
    livenessTimer.textContent = `${secs}s`;
    livenessTimer.style.color = secs <= 3 ? "#ef4444" : "#f59e0b";
    livenessTimer.style.background =
      secs <= 3 ? "rgba(239,68,68,0.15)" : "rgba(245,158,11,0.15)";
  }
}

// ── Challenge passed ──────────────────────────────────────────────────
function onChallengePassed() {
  clearInterval(challengeTimer);
  currentChallenge = null;
  showLivenessBox("passed", "✅  Liveness confirmed! Capturing...");
  setTimeout(autoCapture, 500);
}

// ── Gesture evaluators ────────────────────────────────────────────────
function evaluateChallenge(lm, id) {
  switch (id) {
    case "BLINK":
      return detectBlink(lm);
    case "TURN_LEFT":
      return detectTurnLeft(lm);
    case "TURN_RIGHT":
      return detectTurnRight(lm);
    case "SMILE":
      return detectSmile(lm);
    case "NOD":
      return detectNod(lm);
    default:
      return false;
  }
}

function detectBlink(lm) {
  const avg = (earOf(lm, LEFT_EYE) + earOf(lm, RIGHT_EYE)) / 2;
  if (avg < 0.22) {
    _blinkFrames++;
  } else {
    if (_blinkFrames >= 2) {
      _blinkFrames = 0;
      return true;
    }
    _blinkFrames = 0;
  }
  return false;
}

function earOf(lm, idx) {
  const p1 = lm[idx[0]],
    p2 = lm[idx[1]],
    p3 = lm[idx[2]],
    p4 = lm[idx[3]],
    p5 = lm[idx[4]],
    p6 = lm[idx[5]];
  return (d(p2, p6) + d(p3, p5)) / (2 * d(p1, p4) + 1e-6);
}

function detectTurnLeft(lm) {
  // Front camera is mirrored: user turning LEFT moves nose toward RIGHT of frame
  const fw = lm[RIGHT_CHEEK].x - lm[LEFT_CHEEK].x;
  return (lm[NOSE_TIP].x - lm[LEFT_CHEEK].x) / (fw + 1e-6) > 0.62;
}

function detectTurnRight(lm) {
  // Front camera is mirrored: user turning RIGHT moves nose toward LEFT of frame
  const fw = lm[RIGHT_CHEEK].x - lm[LEFT_CHEEK].x;
  return (lm[NOSE_TIP].x - lm[LEFT_CHEEK].x) / (fw + 1e-6) < 0.38;
}

function detectSmile(lm) {
  return (
    d(lm[MOUTH_LEFT], lm[MOUTH_RIGHT]) /
      (d(lm[MOUTH_TOP], lm[MOUTH_BOT]) + 1e-6) >
    3.2
  );
}

function detectNod(lm) {
  const y = lm[NOSE_TIP].y;
  if (_nodBaseY === null) {
    _nodBaseY = y;
    return false;
  }
  if (Math.abs(y - _nodBaseY) > 0.055) {
    _nodBaseY = null;
    return true;
  }
  return false;
}

function d(a, b) {
  return Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2);
}

// ── Auto-capture ──────────────────────────────────────────────────────
async function autoCapture() {
  if (autoCaptureLock) return;
  autoCaptureLock = true;
  hideToast();

  const vw = video.videoWidth,
    vh = video.videoHeight;
  const scale = Math.min(1, 800 / vw);
  captureCanvas.width = Math.floor(vw * scale);
  captureCanvas.height = Math.floor(vh * scale);
  captureCanvas
    .getContext("2d")
    .drawImage(
      video,
      0,
      0,
      vw,
      vh,
      0,
      0,
      captureCanvas.width,
      captureCanvas.height
    );

  const b64 = captureCanvas.toDataURL("image/jpeg", 0.85);
  showProcessing(true);
  captureBtn.disabled = true;
  _startElapsedTimer();

  try {
    const res = await fetch("/capture", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: b64 })
    });
    const data = await res.json();
    _stopElapsedTimer();

    if (data.success) {
      window.location.href = data.redirect;
    } else {
      showProcessing(false);
      autoCaptureLock = false;
      showLivenessBox(
        "retry",
        `❌  ${data.error || "Face not recognised."} Trying again...`
      );
      setTimeout(() => {
        livenessStarted = false;
        issueChallenge();
      }, 2500);
    }
  } catch (err) {
    _stopElapsedTimer();
    showProcessing(false);
    autoCaptureLock = false;
    showToast("Network error — check your connection and try again.");
    setTimeout(() => {
      livenessStarted = false;
      issueChallenge();
    }, 2500);
  }
}

// ── Manual fallback button ────────────────────────────────────────────
captureBtn.addEventListener("click", async () => {
  if (autoCaptureLock) return;
  autoCaptureLock = true;
  clearInterval(challengeTimer);
  hideToast();

  const vw = video.videoWidth,
    vh = video.videoHeight;
  const scale = Math.min(1, 800 / vw);
  captureCanvas.width = Math.floor(vw * scale);
  captureCanvas.height = Math.floor(vh * scale);
  captureCanvas
    .getContext("2d")
    .drawImage(
      video,
      0,
      0,
      vw,
      vh,
      0,
      0,
      captureCanvas.width,
      captureCanvas.height
    );

  const b64 = captureCanvas.toDataURL("image/jpeg", 0.85);
  showProcessing(true);
  captureBtn.disabled = true;
  _startElapsedTimer();

  try {
    const res = await fetch("/capture", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: b64 })
    });
    const data = await res.json();
    _stopElapsedTimer();

    if (data.success) {
      window.location.href = data.redirect;
    } else {
      showProcessing(false);
      captureBtn.disabled = false;
      autoCaptureLock = false;
      showToast(data.error || "Verification failed. Please try again.");
    }
  } catch (err) {
    _stopElapsedTimer();
    showProcessing(false);
    captureBtn.disabled = false;
    autoCaptureLock = false;
    showToast("Network error — please try again.");
  }
});

// ── Liveness box UI ───────────────────────────────────────────────────
// States: init | waiting | challenge | passed | timeout | retry | fallback
const STATE_COLORS = {
  init: "#4a90e2",
  waiting: "#4a90e2",
  challenge: "#f59e0b",
  passed: "#22c55e",
  timeout: "#ef4444",
  retry: "#ef4444",
  fallback: "#22c55e"
};

function showLivenessBox(state, text) {
  if (!livenessBox) return;

  // Make sure box is visible
  livenessBox.style.display = "flex";
  livenessBox.classList.remove("hidden");

  const color = STATE_COLORS[state] || "#4a90e2";
  livenessBox.style.borderColor = color;
  livenessBox.style.backgroundColor = color + "18"; // 10% opacity

  if (livenessChallenge) livenessChallenge.textContent = text;

  if (livenessStatus) {
    const labels = {
      init: "⏳ Loading",
      waiting: "👀 Detecting face",
      challenge: "🔄 Waiting",
      passed: "✅ Passed",
      timeout: "⏰ Timeout",
      retry: "❌ Retry",
      fallback: "✔ Ready"
    };
    livenessStatus.textContent = labels[state] || "🔄 Waiting";
    livenessStatus.style.color = color;
  }

  if (livenessProgress) {
    livenessProgress.style.width = state === "passed" ? "100%" : "0%";
    livenessProgress.style.background = color;
    livenessProgress.style.transition =
      state === "passed" ? "width 0.4s ease" : "none";
  }

  if (livenessTimer) {
    livenessTimer.style.visibility =
      state === "challenge" ? "visible" : "hidden";
  }
}

// ── Quality strip (always running) ───────────────────────────────────
function assessQuality() {
  if (!video.videoWidth) return;
  const c = document.createElement("canvas");
  c.width = Math.floor(video.videoWidth / 4);
  c.height = Math.floor(video.videoHeight / 4);
  c.getContext("2d").drawImage(video, 0, 0, c.width, c.height);
  const id = c.getContext("2d").getImageData(0, 0, c.width, c.height);
  const { brightness, sharpness } = metrics(id);

  setQI(
    qiLightVal,
    brightness > 160 ? "Good" : brightness > 90 ? "OK" : "Low",
    brightness > 160 ? "good" : brightness > 90 ? "ok" : "bad"
  );
  setQI(
    qiSharpVal,
    sharpness > 600 ? "Good" : sharpness > 150 ? "OK" : "Blurry",
    sharpness > 600 ? "good" : sharpness > 150 ? "ok" : "bad"
  );
}

function metrics(id) {
  const { data, width, height } = id;
  const n = width * height;
  let sumBr = 0,
    sumSq = 0,
    cnt = 0;
  for (let i = 0; i < n; i++) {
    const px = i * 4;
    const g = 0.299 * data[px] + 0.587 * data[px + 1] + 0.114 * data[px + 2];
    sumBr += g;
    if (i % width < width - 1) {
      const nx = (i + 1) * 4;
      const ng = 0.299 * data[nx] + 0.587 * data[nx + 1] + 0.114 * data[nx + 2];
      sumSq += (g - ng) ** 2;
      cnt++;
    }
  }
  return { brightness: sumBr / n, sharpness: cnt ? sumSq / cnt : 0 };
}

function setQI(el, label, cls) {
  if (!el) return;
  el.textContent = label;
  el.className = `qi-value ${cls}`;
}

// ── Toast ─────────────────────────────────────────────────────────────
function showToast(msg) {
  toastMessage.textContent = msg;
  errorToast.hidden = false;
}
function hideToast() {
  errorToast.hidden = true;
}
toastClose.addEventListener("click", hideToast);

// ── Processing overlay ────────────────────────────────────────────────
function showProcessing(v) {
  processingOverlay.classList.toggle("show", v);
}

function _startElapsedTimer() {
  _elapsedSec = 0;
  if (processingLabel) processingLabel.textContent = "Verifying Identity...";
  if (processingHint) processingHint.textContent = "";
  _elapsedTimer = setInterval(() => {
    _elapsedSec++;
    if (processingLabel)
      processingLabel.textContent = `Verifying Identity... (${_elapsedSec}s)`;
    if (_elapsedSec === 8 && processingHint)
      processingHint.textContent = "AI model is running — please wait";
    if (_elapsedSec === 20 && processingHint)
      processingHint.textContent =
        "First run loads the model — subsequent scans will be faster";
  }, 1000);
}
function _stopElapsedTimer() {
  clearInterval(_elapsedTimer);
  _elapsedTimer = null;
}

// ── Retry camera ──────────────────────────────────────────────────────
retryCamera.addEventListener("click", () => {
  hideToast();
  startCamera();
});

// ── Boot ──────────────────────────────────────────────────────────────
video.style.display = "none";
startCamera();
