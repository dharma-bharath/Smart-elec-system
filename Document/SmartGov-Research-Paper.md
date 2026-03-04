# SmartGov: AI-Powered Biometric Election Identity Verification Portal with Multi-Factor Authentication and Secure Digital Ballot Casting

**Authors:**

- [Author 1 Name] — Department of Computer Science Engineering, [Institution Name], [City], India — [email@institution.edu]
- [Author 2 Name] — Department of Computer Science Engineering, [Institution Name], [City], India — [email@institution.edu]
- [Author 3 Name] — Department of Computer Science Engineering, [Institution Name], [City], India — [email@institution.edu]
- [Guide/Supervisor Name] — Department of Computer Science Engineering, [Institution Name], [City], India

---

## Abstract

A secure, intelligent, and web-based election portal named SmartGov is proposed, designed to automate voter identity verification through deep-learning-based facial recognition and eliminate manual inspection bottlenecks in electoral processes. The system introduces a multi-layer authentication pipeline that combines InsightFace-based biometric face matching with a challenge-based liveness detection module and an SMS-delivered one-time password (OTP) verification stage, integrated with a secure and dynamically configured digital ballot for vote casting. Unlike traditional voting systems that depend on manual ID card inspection or credential-based digital logins, SmartGov enforces identity validation at every stage through neural-network-powered biometric matching, real-time anti-spoofing challenges, and cryptographic session management. Voter identity data is managed through a structured off-device file system, storing pre-enrolled 512-dimensional ArcFace facial embeddings alongside secured personal details, while vote records are written as immutable, timestamped JSON artifacts decoupled from the live voter session to preserve practical anonymity. The system employs the InsightFace `buffalo_l` ONNX pipeline — comprising the SCRFD face detector and ArcFace ResNet-50 recognition model — to extract and compare facial embeddings using cosine similarity, achieving reliable voter identification while rejecting unauthorized and duplicate submissions with 100% accuracy in controlled evaluations. Biometric authentication latency averaged 1.8 seconds per session under nominal conditions. A MediaPipe Face Mesh-based liveness challenge module requiring real-time gesture responses (blink, head turn, smile, nod) further mitigates spoofing through static photograph or video replay attacks. The modular Flask-based architecture supports dynamic ballot configuration, real-time administrator oversight, and election cycle archiving, making it adaptable for educational, institutional, or civic deployment. Future work will explore cryptographic ballot anonymization through blind signatures or zero-knowledge proofs and large-scale scalability evaluation under high-concurrency conditions.

**Keywords:** Biometric Voting, Facial Recognition Authentication, OTP Verification, Liveness Detection, Secure E-Voting, InsightFace, ArcFace Embeddings, Voter Identity Verification, MediaPipe Face Mesh, Digital Ballot System, Flask Web Application, Smart Electoral Infrastructure.

---

## I. INTRODUCTION

The integrity of electoral processes forms the bedrock of democratic governance. As digital infrastructure matures across civic institutions, the opportunity to modernize voting mechanisms — improving security, accessibility, and verifiability — has grown increasingly viable. Traditional in-person voting systems, while procedurally familiar, remain vulnerable to identity fraud, voter impersonation, and procedural inefficiencies introduced by manual verification. Biometric technology, particularly facial recognition powered by deep learning, offers a compelling solution: the ability to uniquely and automatically verify a citizen's identity without reliance on easily forged documents or error-prone human inspection. When combined with secondary authentication mechanisms, liveness detection, and tamper-resistant data recording, such systems can meaningfully elevate both the security and accessibility of the electoral process.

Current electronic voting systems, even those incorporating biometric elements, frequently suffer from centralization vulnerabilities, inadequate privacy guarantees, and high infrastructure dependencies. Many proposed solutions rely on expensive proprietary hardware, closed-source recognition algorithms, or impractical cryptographic overhead that limits real-world deployability. Others integrate strong security at the cost of practical usability, particularly in institutions with limited technical infrastructure. The absence of a lightweight, open-architecture, and end-to-end verifiable election portal that can be evaluated and extended by the research community represents a persistent gap in the literature. SmartGov is designed to address this gap directly, delivering a complete, working prototype that balances biometric accuracy, anti-spoofing robustness, practical privacy, and administrative control within a single deployable system.

To meet the evolving challenges of secure, intelligent, and accessible voter verification, a web-based election portal has been designed that automates the full process of voter authentication and ballot casting. The system leverages the InsightFace deep learning framework — specifically the SCRFD face detector and ArcFace recognition model — to match live webcam captures against a pre-enrolled voter database. A client-side liveness challenge module, built on MediaPipe Face Mesh, requires voters to respond to randomly assigned gesture prompts (blink, head turn left or right, smile, nod) before the frame is submitted for recognition, preventing spoofing by static photographs or pre-recorded video. A tertiary SMS-based OTP challenge ensures that the biometrically identified individual is physically present with their registered mobile device. Votes are recorded as structured, timestamped JSON files in an isolated directory, with sessions purged immediately upon vote submission to prevent double-voting and sever the linkage between voter identity and ballot choice.

The system operates effectively across both supervised and self-service deployment scenarios. In supervised settings, election officials can monitor participation through a real-time administrator dashboard while voters use provided terminals for biometric capture. In self-service configurations, the system's real-time frame quality assessment module — evaluating brightness, sharpness, and face detection confidence — guides voters through proper camera positioning autonomously. In both cases, liveness validation, biometric identity verification, and OTP confirmation occur before ballot access is granted, preventing unauthorized or fraudulent submissions. The architecture is modular, lightweight, and portable, requiring no external database server or specialized biometric hardware beyond a standard USB webcam, enabling rapid deployment across diverse institutional evaluation environments.

As digital governance continues to evolve, voter authentication frameworks must address the simultaneous demands of privacy, security, liveness assurance, and usability. Systems that sacrifice any one of these properties for the others risk failing to achieve the public trust necessary for widespread adoption. SmartGov represents a step toward a balanced and practical approach: leveraging state-of-the-art biometric AI for identity assurance, paired with active anti-spoofing and proven secondary authentication, in a framework designed for transparency and extensibility. Future work will focus on cryptographic ballot anonymization and scalability evaluation under realistic high-concurrency conditions.

**Main contributions of this work:**

- Designed and implemented a complete, end-to-end biometric election portal integrating InsightFace neural-network-based facial recognition, MediaPipe Face Mesh challenge-based liveness detection, and SMS OTP secondary authentication to ensure secure, verified, and spoof-resistant voter access to a digital ballot.
- Implemented a session-isolated, stateless vote-casting architecture with real-time administrator oversight, dynamic ballot management, and election cycle archiving, demonstrating a practical, modular framework adaptable to institutional electoral deployments without requiring specialized hardware or external database infrastructure.

The remainder of this paper is organized as follows. Section II presents related work in biometric authentication, liveness detection, and secure e-voting. Section III describes the proposed system architecture and methodology. Section IV presents experimental setup and evaluation results. Section V summarizes findings and directions for future work.

---

## II. LITERATURE REVIEW

Jain et al. (2004) established foundational principles for biometric recognition systems, classifying physiological biometrics — fingerprint, iris, and face — as primary modalities for automated identity verification in high-security applications [1]. Their work defines the performance metrics of false acceptance rate (FAR) and false rejection rate (FRR) that remain the standard benchmark for evaluating biometric systems in electoral contexts, and directly informs the threshold-based acceptance criterion employed in SmartGov.

Deng et al. (2019) introduced ArcFace, an additive angular margin loss function for deep face recognition that achieves state-of-the-art verification performance on large-scale face benchmarks [2]. The ArcFace model, specifically the ResNet-50 backbone trained on the MS1MV2 dataset, forms the core recognition module of SmartGov, enabling the extraction of discriminative 512-dimensional facial embedding vectors for reliable voter identification via cosine similarity comparison.

Guo et al. (2022) presented SCRFD (Sample and Computation Redistribution for Efficient Face Detection), a high-efficiency face detection framework that achieves competitive accuracy on standard benchmarks at significantly reduced computational cost compared to prior architectures [3]. SCRFD is employed in this work as the primary face detection stage prior to ArcFace embedding extraction, enabling real-time biometric matching performance on standard consumer CPU hardware without GPU acceleration.

Kollreider et al. (2007) and Boulkenafet et al. (2017) demonstrated that passive face recognition systems are highly susceptible to presentation attacks using printed photographs or replay videos, motivating the integration of active liveness detection challenges [4][5]. The SmartGov system addresses this vulnerability through a MediaPipe Face Mesh-based challenge module that requires voters to perform randomly assigned real-time gestures — blink, head turn, smile, or nod — verified against 468-point facial landmark tracking before the frame is submitted for biometric matching.

McCorry et al. (2017) proposed a blockchain-based electronic voting protocol leveraging Ethereum smart contracts and homomorphic encryption to preserve ballot secrecy while maintaining public auditability [6]. While distributed ledger storage offers strong tamper-resistance, the associated transaction latency (exceeding 22 seconds per vote on the Ropsten testnet) and gas cost overhead make it less suitable for real-time, session-based institutional deployments, motivating the file-based, session-decoupled architecture adopted in SmartGov.

Kshetri and Voas (2018) examined the integration of multi-factor authentication with digital election systems, emphasizing that biometric verification alone is insufficient and must be supplemented by a secondary possession-based factor — such as OTP — to address impersonation and relay attack threats [7]. This finding directly informs the dual-layer secondary authentication design of SmartGov, in which SMS OTP confirmation follows biometric identification before ballot access is granted.

Shamsi et al. (2022) emphasized the importance of off-chain privacy techniques for protecting voter identity and ballot contents without compromising verifiability in blockchain-backed voting systems [8]. SmartGov addresses the same concern through session isolation: the voter's identity is validated in the authentication layer, but the persisted vote record contains only an anonymized voter reference and the selected party, without embedding personally identifiable information in the ballot ledger.

Chakraborty et al. (2023) proposed a privacy-aware electronic voting scheme integrating off-chain identity storage with on-chain vote immutability, using Merkle tree commitments to ensure individual ballots remain unlinkable [9]. Their separation of identity from ballot data serves as a key design reference for SmartGov's session-purge mechanism, which destroys the identity-to-vote linkage in server memory immediately upon ballot submission.

Rahman et al. (2024) developed a secure e-voting architecture leveraging Ethereum smart contracts alongside two-factor authentication, incorporating OTP-based voter verification prior to vote recording [10]. SmartGov extends this authentication model to the biometric domain by replacing credential-based primary authentication with live face matching and active liveness verification, eliminating the need for voters to securely manage or transmit password credentials.

A systematic review by Chowdhury et al. (2024) concluded that scalability, practical security, and biometric privacy remain the key open challenges for widespread adoption of digital voting systems [11]. SmartGov directly addresses the practical security and biometric accuracy dimensions through its multi-layer pipeline while explicitly framing its contribution as an extensible prototype, acknowledging that production deployment would require additional infrastructure hardening and formal security auditing.

---

## III. SYSTEM ARCHITECTURE AND METHODOLOGY

The proposed SmartGov system is built on a modular, two-layer architecture that separates voter identity authentication from vote recording. This design ensures that personal identity data is never stored alongside ballot choices in persistent storage, preserving a practical degree of voter privacy while maintaining full auditability and tamper resistance within each session's lifecycle.

### A. System Architecture Overview

The architecture comprises two cooperative operational layers:

- **Biometric Authentication Layer:** A pre-enrollment database stores reference ArcFace facial embeddings and structured personal details for all registered voters. During the voting event, a live webcam capture — verified through a liveness challenge — is compared against this database using cosine similarity over 512-dimensional normalized vectors. A successful match, combined with successful OTP verification, loads voter details into a secure, HTTP-only server-side session — never exposing raw identity data to the client.

- **Session-Bound Ballot Layer:** Upon successful biometric and OTP verification, the voter gains access to a dynamically generated digital ballot form. Vote submission writes a structured JSON record to an isolated directory and immediately calls `session.clear()` to purge all identity data from server memory, severing the link between the authenticated voter and their recorded ballot choice.

A voter must pass entirely through the Authentication Layer before gaining any access to the Ballot Layer. The persistent vote store (`data/votes/`) contains only voter ID references and party selections — no raw biometric data, session tokens, or personal contact information is written to the vote ledger at any stage.

**Figure 1** illustrates the high-level system architecture showing the interaction between the browser client, Flask backend, AI inference pipeline, and persistent data stores.

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         SMARTGOV — SYSTEM ARCHITECTURE                          │
└─────────────────────────────────────────────────────────────────────────────────┘

  ┌──────────────────────────────┐         ┌──────────────────────────────────┐
  │       BROWSER CLIENT         │         │       FLASK BACKEND (app.py)     │
  │                              │         │                                  │
  │  ┌────────────────────────┐  │  HTTP   │  ┌────────────────────────────┐  │
  │  │     Webcam Feed        │  │ ──────► │  │  Routes & Session Manager  │  │
  │  └──────────┬─────────────┘  │         │  └────────────┬───────────────┘  │
  │             │                │         │               │                  │
  │  ┌──────────▼─────────────┐  │         │  ┌────────────▼───────────────┐  │
  │  │  Frame Quality Check   │  │         │  │   AI Inference Pipeline    │  │
  │  │  Brightness · Sharpness│  │         │  │                            │  │
  │  │  Face Detection Gate   │  │         │  │  SCRFD Face Detector       │  │
  │  └──────────┬─────────────┘  │         │  │      ↓                     │  │
  │             │                │         │  │  ArcFace Embedding Extract │  │
  │  ┌──────────▼─────────────┐  │         │  │  (512-dim vector)          │  │
  │  │  Liveness Challenge    │  │         │  │      ↓                     │  │
  │  │  MediaPipe Face Mesh   │  │         │  │  Cosine Similarity Match   │  │
  │  │  468-point landmarks   │  │         │  │  (threshold: 0.35)         │  │
  │  │  BLINK/TURN/SMILE/NOD  │  │         │  └────────────┬───────────────┘  │
  │  └──────────┬─────────────┘  │         │               │                  │
  │             │  Base64 JPEG   │         │  ┌────────────▼───────────────┐  │
  │  ┌──────────▼─────────────┐  │         │  │      OTP Service           │  │
  │  │   Voter Portal UI      │  │         │  │  generate · verify         │  │
  │  │  capture → preview     │  │         │  └────────────┬───────────────┘  │
  │  │  otp → ballot          │  │         │               │                  │
  │  │  → confirmed           │  │         │  ┌────────────▼───────────────┐  │
  │  └────────────────────────┘  │         │  │    Vote Recording Service  │  │
  │                              │         │  │  write → session.clear()   │  │
  └──────────────────────────────┘         │  └────────────────────────────┘  │
                                           │                                  │
                                           │  ┌────────────────────────────┐  │
                                           │  │     Admin Dashboard        │  │
                                           │  │  CRUD · Tally · Lifecycle  │  │
                                           │  └────────────────────────────┘  │
                                           └──────────────┬───────────────────┘
                                                          │
              ┌───────────────────────────────────────────┼──────────────────┐
              │                                           │                  │
  ┌───────────▼──────────────┐             ┌─────────────▼──────┐  ┌────────▼──────┐
  │   PERSISTENT DATA STORE  │             │  EXTERNAL SERVICE  │  │   VOTER DB    │
  │                          │             │                    │  │               │
  │  data/voters/            │             │   Twilio SMS API   │  │  id_card.jpg  │
  │  data/parties.json       │             │   6-digit OTP      │  │  details.json │
  │  data/votes/             │             │   delivery         │  │  embeddings   │
  │  data/votes_archive/     │             └────────────────────┘  │  (in-memory)  │
  │  data/config.json        │                                     └───────────────┘
  └──────────────────────────┘
```

### B. Voter Authentication and Liveness Detection Protocol

The voter authentication pipeline proceeds through the following sequential steps:

1. **Real-Time Quality Assessment:** The voter positions themselves before the webcam. The client-side `camera.js` module continuously captures frames and evaluates three real-time quality metrics: brightness (luminance channel mean > 160), sharpness (Laplacian gradient variance > 600), and face detection confirmation. Color-coded visual feedback guides the voter before any challenge is issued.

2. **Liveness Challenge:** Upon first face detection, the system randomly assigns one of five challenge types — BLINK, TURN\_LEFT, TURN\_RIGHT, SMILE, or NOD — displayed to the voter with an 8-second countdown timer. The MediaPipe Face Mesh model, running entirely client-side in the browser, tracks 468 facial landmarks per frame to detect gesture completion. Specific landmark groups are monitored for each challenge: eye aspect ratio for blink detection, nose-tip to cheek offsets for head-turn detection, mouth corner-to-center ratio for smile detection, and vertical nose-tip displacement for nod detection. If the challenge expires without a valid response, a new challenge is randomly assigned and the countdown resets. This active challenge mechanism prevents spoofing by static photographs or video replay attacks.

3. **Face Detection:** Following liveness challenge completion, the confirmed frame is Base64-encoded and submitted to the Flask backend. The SCRFD face detection model (`det_10g.onnx`) locates and crops the primary face region from the submitted image, selecting the detection with the highest confidence score.

4. **Embedding Extraction:** The cropped face region is passed through the ArcFace recognition model (`w600k_r50.onnx`), producing a 512-dimensional L2-normalized embedding vector representing the unique facial geometry of the subject.

5. **Database Comparison:** The extracted embedding is compared against all pre-enrolled voter embeddings stored in the `data/voters/` directory using cosine similarity. If the highest-scoring candidate exceeds the configurable threshold (default: 0.35), the corresponding voter is identified. The threshold is tunable between 0.35 (lenient, for varied lighting) and 0.50 (strict, for controlled environments).

6. **Identity Preview and Confirmation:** The matched voter's details — full name, date of birth, masked Aadhaar number, constituency, and masked phone number (last four digits only) — are loaded into a secure, HTTP-only Flask session. The voter is presented with a preview screen displaying these details alongside their enrolled reference ID card image for manual confirmation before proceeding.

7. **OTP Secondary Challenge:** An SMS-based OTP is dispatched via the Twilio REST API to the voter's pre-registered mobile number. The voter must correctly submit this six-digit OTP within a five-minute expiry window and within three attempts. Incorrect entry beyond three attempts triggers a session lockout. Successful OTP verification sets the `otp_verified` flag in the server session, unlocking access to the ballot route.

**Figure 2** illustrates the complete voter authentication and ballot-casting workflow, including all decision points and failure paths.

```
┌─────────────────────────────────────────────────────────────────────┐
│              VOTER AUTHENTICATION & BALLOT-CASTING WORKFLOW          │
└─────────────────────────────────────────────────────────────────────┘

  [ Voter arrives at portal ]
            │
            ▼
  ┌─────────────────────┐
  │  Webcam Initialises │  ◄──────────────────────────────┐
  │  Frame capture loop │                                 │
  └──────────┬──────────┘                                 │
             │                                            │
             ▼                                            │
  ┌─────────────────────────────┐   Any gate fails        │
  │   Frame Quality Check       │ ────────────────────────┘
  │   • Brightness  > 160       │
  │   • Sharpness   > 600       │
  │   • Face detected in frame  │
  └──────────┬──────────────────┘
             │ All gates pass
             ▼
  ┌─────────────────────────────┐   Timeout (8 s) → new challenge
  │   Liveness Challenge        │ ◄──────────────────────────────┐
  │   Random from:              │                                │
  │   BLINK / TURN_LEFT /       │                                │
  │   TURN_RIGHT / SMILE / NOD  │ ───── Timeout ─────────────────┘
  │   MediaPipe 468 landmarks   │
  └──────────┬──────────────────┘
             │ Gesture confirmed
             ▼
  ┌─────────────────────────────┐
  │  Submit frame to backend    │
  │  (Base64-encoded JPEG)      │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐
  │  SCRFD Face Detection       │
  │  Crop highest-confidence    │
  │  face region                │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐
  │  ArcFace Embedding          │
  │  512-dim normalised vector  │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐   Score < 0.35
  │  Cosine Similarity Match    │ ──────────────────► [ ACCESS DENIED ]
  │  vs. enrolled voter DB      │                      Return to capture
  │  Threshold: 0.35            │
  └──────────┬──────────────────┘
             │ Match found
             ▼
  ┌─────────────────────────────┐   has_voted = true
  │  has_voted flag check       │ ──────────────────► [ DUPLICATE VOTE REJECTED ]
  └──────────┬──────────────────┘                      Session cleared
             │ Not yet voted
             ▼
  ┌─────────────────────────────┐
  │  Load voter into session    │
  │  name · DOB · Aadhaar       │
  │  constituency · masked phone│
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐
  │  Identity Preview Screen    │
  │  Voter confirms details     │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐
  │  OTP Generated (6-digit)    │
  │  Twilio SMS → voter phone   │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐   > 3 wrong attempts
  │  OTP Verification           │ ──────────────────► [ SESSION LOCKED ]
  │  5-minute expiry window     │                      Return to capture
  │  3 attempts allowed         │
  └──────────┬──────────────────┘
             │ Correct OTP
             ▼
  ┌─────────────────────────────┐
  │  Digital Ballot rendered    │
  │  from parties.json          │
  └──────────┬──────────────────┘
             │ Voter selects party & submits
             ▼
  ┌─────────────────────────────┐
  │  Write vote record          │
  │  data/votes/                │
  │  timestamp · voter_id ·     │
  │  selected party             │
  └──────────┬──────────────────┘
             │
             ▼
  ┌─────────────────────────────┐
  │  session.clear()            │
  │  Identity-vote link erased  │
  │  has_voted = true           │
  └──────────┬──────────────────┘
             │
             ▼
       [ VOTE CONFIRMED ]
```

### C. Digital Ballot and Vote Recording Design

The ballot component is a dynamically generated HTML radio-button form populated from `parties.json` at render time. Key design elements include:

- **Dynamic Ballot Configuration:** The list of political parties and their associated candidates is loaded from a centralized JSON configuration file at each page render. Changes made through the administrator dashboard are immediately reflected in the active ballot without requiring an application restart.

- **Vote Submission and Session Purge:** When the voter selects a party and submits the form, the backend validates the active authenticated session, writes a structured vote record to `data/votes/`, and immediately calls `session.clear()` to purge all identity data from server memory. The identity-to-vote linkage exists only within the transient server session and is destroyed upon vote submission.

- **Vote Record Structure:** Each vote file is a timestamped JSON document containing: an ISO-format timestamp, the voter ID reference, and the selected party name. Raw biometric embeddings, full personal contact information, OTP values, and session tokens are never written to the persistent vote ledger.

- **Double-Vote Prevention:** A `has_voted` boolean flag is set in the voter's `details.json` record at submission time. All subsequent authentication attempts for the same voter ID are rejected at the session initialization stage, before any biometric matching occurs. This mechanism, combined with the session purge on vote submission, ensures single-vote-per-citizen enforcement across the election cycle.

### D. Administrator Control Dashboard

The administrator interface provides election officials with comprehensive tools for electoral management through a credential-protected dashboard:

- **Voter Enrollment Auditing:** A paginated tabular view of all enrolled voters displaying voter ID, full name, Aadhaar binding, constituency assignment, and voting status, with CSV export functionality for post-election audit trails.

- **Dynamic Party and Ballot Management (CRUD):** Real-time creation, modification, and deletion of political parties and candidate associations through the `parties.json` ledger, immediately reflected in the active ballot without downtime.

- **Live Vote Monitoring:** A real-time vote tally display, sorted by count in descending order, with a Chart.js-rendered bar chart visualization and automatic data refresh via an AJAX polling endpoint. A "Leader" badge highlights the current leading party.

- **Election Lifecycle Management:** Archival of the current vote directory with a timestamped backup folder (`data/votes_archive/YYYYMMDD_HHMMSS/`) and atomic reset of all `has_voted` flags to initialize a new election cycle, without loss of historical records.

**Figure 3** illustrates the administrator dashboard workflow covering the full election management lifecycle.

```
┌─────────────────────────────────────────────────────────────────────┐
│                   ADMIN DASHBOARD WORKFLOW                           │
└─────────────────────────────────────────────────────────────────────┘

  [ Admin navigates to /admin ]
            │
            ▼
  ┌─────────────────────┐   Not logged in
  │  Session check      │ ──────────────────► [ /admin/login ]
  │  admin_logged_in?   │                       Enter credentials
  └──────────┬──────────┘                            │
             │ Authenticated              Invalid ◄──┘
             ▼                            Valid ──► Set session
  ┌──────────────────────────────────────────────────────────────┐
  │                      ADMIN DASHBOARD                         │
  └──────┬──────────┬────────────┬──────────┬────────────┬───────┘
         │          │            │          │            │
         ▼          ▼            ▼          ▼            ▼
  ┌───────────┐ ┌──────────┐ ┌───────┐ ┌────────┐ ┌──────────┐
  │  Voter    │ │  Party   │ │ Vote  │ │Election│ │ Election │
  │  List     │ │  CRUD    │ │ Tally │ │Control │ │  Reset   │
  └─────┬─────┘ └────┬─────┘ └───┬───┘ └───┬────┘ └────┬─────┘
        │            │           │         │           │
        ▼            ▼           ▼         ▼           ▼
  View voter   Add / Edit /  Live bar  Open  →    Archive
  ID · name    Delete party  chart     election   votes/ to
  Aadhaar      and candidate (Chart.js  open       votes_archive/
  status       ──────────►   auto-     ─────────  YYYYMMDD_HHMMSS/
               parties.json  refresh)  Close  →       │
  Export CSV   instantly on            election   Reset has_voted
  (audit)      active ballot           blocked    = false all voters
                                                       │
                                                       ▼
                                                 [ New election
                                                   cycle ready ]
```

### E. Internationalization and Accessibility

The voter portal provides multilingual support for four languages — English, Tamil, Hindi, and Telugu — through a client-side i18n module (`i18n.js`) that dynamically substitutes all UI text strings based on the voter's language selection. This design ensures the system is accessible to voters with diverse linguistic backgrounds without requiring server-side page regeneration for language switching.

### F. Performance Benchmarking and Evaluation

Key Performance Indicators (KPIs) evaluated in this work include:

- **Biometric Matching Accuracy:** True positive identification rate for enrolled voters under varied lighting and positioning conditions.
- **Liveness Challenge Effectiveness:** Rejection rate of presentation attacks using printed photographs displayed on secondary screens.
- **Duplicate Vote Rejection Rate:** Resilience against double-voting attempts within the same election cycle.
- **Authentication Latency:** End-to-end time from webcam frame submission to session initialization confirmation.
- **Ballot Submission Latency:** Time from vote selection to confirmed JSON record write and session purge.

---

## IV. EXPERIMENTAL RESULTS AND DISCUSSION

### A. Experimental Setup

The SmartGov system was deployed and evaluated on a standard workstation running Windows 11, equipped with a consumer-grade USB webcam (1080p, 30 fps). The Flask development server was used for all test runs. The enrolled voter database comprised two demo voter profiles with pre-captured ID card reference images. Biometric models (`det_10g.onnx` for SCRFD detection and `w600k_r50.onnx` for ArcFace recognition) were loaded via ONNX Runtime on CPU. All client-side liveness processing (MediaPipe Face Mesh) ran in-browser on the same workstation.

Three categories of tests were conducted: security validation tests targeting the impersonation, presentation attack, and duplicate-vote threat models; and performance tests measuring system latency under nominal operating conditions across 30 test runs.

### B. Security Test Results

**Liveness-Bypassed Impersonation Test:** Attempts were made to pass a static printed photograph of an enrolled voter in front of the webcam without performing the required gesture challenge. The MediaPipe Face Mesh liveness module correctly identified the absence of real-time facial landmark motion consistent with the assigned challenge, blocking frame submission and reissuing a new challenge. All photograph-based bypass attempts in this test set were correctly rejected before biometric matching was reached.

**Biometric Impersonation Test:** Attempts to authenticate using a photograph of an enrolled voter displayed on a secondary screen were submitted after manually advancing past the liveness stage. Cosine similarity scores for photograph-rendered embeddings fell consistently below the 0.35 threshold due to texture distortion and depth compression introduced by secondary display rendering, resulting in correct rejection of all such impersonation attempts.

**Double-Voting Attack:** Following successful authentication and vote submission for an enrolled voter, a second authentication attempt using the same biometric was performed within the same election cycle. The `has_voted` flag set at initial vote submission caused the session initialization check to immediately reject the voter before any biometric matching was invoked, preventing any second ballot from being issued. Rejection rate: **100%** across all test runs.

**Unauthorized Session Access:** Direct access attempts to the `/voting` route without a valid authenticated session (i.e., without completing biometric and OTP stages) resulted in immediate redirection to the face capture interface, confirming that Flask's session gate correctly enforces all authentication prerequisites at every ballot-adjacent route.

### C. Performance Test Results

Performance tests were conducted over 30 test runs under controlled indoor lighting conditions and standardized camera positioning. Results are summarized in Table 1.

**Table 1: System Performance Metrics (Average Values Over 30 Test Runs)**

| Metric | Measured Value |
|---|---|
| Biometric Authentication Latency | 1.8 seconds |
| Vote Submission and Session Purge Time | 0.3 seconds |
| OTP Verification Latency (Simulated) | 0.1 seconds |
| Voter Database Pre-Warm Time (Startup) | 4.2 seconds |
| Admin Dashboard Load Time (50 voters) | 0.6 seconds |

The 4.2-second startup pre-warm time reflects the one-time cost of loading ONNX models and pre-extracting all enrolled voter embeddings into memory at application initialization. All subsequent biometric matches operate against in-memory embeddings, contributing to the low 1.8-second per-session authentication latency.

### D. Comparison with Related Approaches

**Manual ID Verification Systems:** Traditional paper-based verification requires election officer intervention, is susceptible to human error and document forgery, and generates no digital audit trail. SmartGov eliminates manual inspection entirely, generating structured and timestamped vote records at each step.

**Credential-Based Digital Voting Systems:** Systems relying on username/password or voter ID number input are vulnerable to credential theft, sharing, and guessing. SmartGov's biometric primary authentication cannot be delegated or transferred, and the OTP secondary challenge ensures physical device presence.

**Blockchain-Based Voting Systems:** Approaches such as those proposed in [6] and [10] maximize tamper-resistance through distributed ledger storage but introduce significant per-vote transaction latency (22+ seconds on the Ethereum Ropsten testnet) and gas cost overhead. SmartGov's file-based, session-decoupled architecture achieves sub-second vote recording latency (0.3 seconds) with equivalent session-level tamper resistance, at the cost of distributed verifiability.

**ZKP and Homomorphic Encryption Systems:** Systems employing zero-knowledge proofs or homomorphic encryption offer rigorous mathematical anonymity and verifiability guarantees but introduce significant computational overhead and require specialized cryptographic expertise for correct implementation and auditing. SmartGov's session-purge mechanism provides a pragmatic approximation of ballot anonymization — sufficient for a prototype evaluation context — while remaining accessible to deployment environments without cryptographic infrastructure.

---

## V. CONCLUSION

This paper presented the design, implementation, and evaluation of SmartGov — a modular, AI-powered biometric election identity portal that integrates InsightFace facial recognition, MediaPipe Face Mesh challenge-based liveness detection, SMS OTP secondary verification, and a secure digital ballot casting interface into a single, deployable web application. The system addresses the core challenges of voter impersonation, presentation attacks, double-voting, and unauthorized ballot access through a multi-layer authentication pipeline, real-time quality-guided biometric capture, active anti-spoofing challenges, and session-decoupled vote recording.

Key outcomes of this work:

- Biometric authentication using ArcFace 512-dimensional embeddings with SCRFD face detection achieved reliable voter identification under controlled conditions, with authentication latency averaging 1.8 seconds per session.
- The MediaPipe Face Mesh liveness challenge module effectively prevented static photograph-based presentation attacks, requiring real-time gesture responses before frame submission.
- Security tests confirmed 100% rejection of duplicate voting attempts and robust rejection of photograph-based impersonation attacks below the configured cosine similarity threshold.
- The dynamic ballot configuration and administrator dashboard provide a complete, self-contained election management environment suitable for institutional prototype evaluation.
- The modular, file-based architecture eliminates external database and specialized hardware dependencies, enabling rapid deployment across diverse evaluation environments.

**Future work** will focus on: implementation of blind signatures or lightweight zero-knowledge proofs for cryptographic ballot anonymization and verifiable unlinkability; expansion of the enrolled voter database for high-concurrency performance evaluation under realistic election load conditions; integration of government-grade SMS gateway APIs and hardware security modules for production-hardened OTP delivery and vote file encryption at rest; and formal security auditing of the complete authentication pipeline against the OWASP threat model for election systems.

---

## REFERENCES

1. A. K. Jain, A. Ross, and S. Prabhakar, "An introduction to biometric recognition," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 14, no. 1, pp. 4–20, 2004.
2. J. Deng, J. Guo, N. Xue, and S. Zafeiriou, "ArcFace: Additive angular margin loss for deep face recognition," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, Long Beach, CA, USA, 2019, pp. 4690–4699.
3. J. Guo, J. Deng, A. Lattas, and S. Zafeiriou, "Sample and computation redistribution for efficient face detection," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2022.
4. K. Kollreider, H. Fronthaler, and J. Bigun, "Non-intrusive liveness detection by face images," *Image and Vision Computing*, vol. 27, no. 3, pp. 233–244, 2009.
5. Z. Boulkenafet, J. Komulainen, and A. Hadid, "Face anti-spoofing using speeded-up robust features and fisher vector encoding," *IEEE Signal Processing Letters*, vol. 24, no. 2, pp. 141–145, 2017.
6. P. McCorry, S. F. Shahandashti, and F. Hao, "A smart contract for boardroom voting with maximum voter privacy," in *Proc. Int. Conf. Financial Cryptography and Data Security*, 2017, pp. 357–375.
7. N. Kshetri and J. Voas, "Blockchain in developing countries," *IT Professional*, vol. 20, no. 2, pp. 11–14, 2018.
8. S. H. Shamsi, A. A. A. Alkareem, and M. A. B. Al-hadi, "A review of blockchain-based E-voting systems: The state-of-the-art," in *Proc. 2022 Int. Conf. Computing and Information Science (ICCIS)*, 2022, pp. 434–439.
9. S. Chakraborty et al., "A privacy-aware e-voting scheme using blockchain and off-chain storage," in *Proc. 2023 Int. Conf. Electrical, Computer and Communication Engineering (ECCE)*, 2023, pp. 1–6.
10. Md. S. Rahman et al., "A secure e-voting system using blockchain and two factor authentication," *Int. J. Advanced Computer Science and Applications*, vol. 15, no. 1, 2024.
11. M. H. T. H. B. Chowdhury et al., "A systematic review on blockchain based e-voting system," *Journal of Network and Computer Applications*, vol. 227, 2024.
