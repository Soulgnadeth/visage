# Visage — ສະຖາປັດຕະຍະກຳ (MVP)

| ລາຍການ | ຄ່າ |
|---|---|
| ອີງໃສ່ | `requirements.md` v0.1 (FR-001 … FR-036, NFR-001 … NFR-015) |
| ເທັກໂນໂລຊີ | Vue 3 + Vite + TypeScript, FastAPI, SQLite |
| ສະບັບ / ວັນທີ | ສະບັບຮ່າງ 0.1 / 2026-12-09 |

---

## 1. ພາບລວມສະຖາປັດຕະຍະກຳ

### 1.1 ຮູບແບບ
**ເວັບແອັບສາມຊັ້ນ ທີ່ເຮັດວຽກໃນເຄື່ອງ ແລະ ເປັນຂະບວນການດຽວ**: ແອັບໜ້າດຽວ Vue 3 ສື່ສານກັບ FastAPI REST API; API ໃຊ້ເອນຈິນໜ້າ (ໂມເດລທີ່ຝຶກມາແລ້ວເທິງ CPU), SQLite ສຳລັບ metadata ແລະ ເອັມເບດດິງ, ແລະ ລະບົບໄຟລ໌ທ້ອງຖິ່ນສຳລັບຮູບ.

```mermaid
flowchart LR
    U[User / Browser] --> FE[Vue 3 SPA<br/>Vite dev server :5173]
    FE -- REST JSON + multipart --> API[FastAPI :8000<br/>routers + schemas]
    API --> SVC[Services layer<br/>Analysis / Person / Recognition / Settings]
    SVC --> ENG[FaceEngine<br/>detect + embed<br/>ONNX Runtime CPU]
    SVC --> GAL[GalleryIndex<br/>in-memory NumPy matrix]
    SVC --> DB[(SQLite<br/>visage.db)]
    SVC --> FS[(File storage<br/>uploads / thumbs / references)]
    API -- static /media --> FS
    GAL -. loads embeddings .-> DB
```

### 1.2 ຂະບວນການຫຼັກ: ວິເຄາະຮູບ (FR-001 … FR-007, FR-015)

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API (POST /analyses)
    participant S as AnalysisService
    participant E as FaceEngine
    participant G as GalleryIndex
    participant D as SQLite + Files
    B->>A: multipart image
    A->>S: validate (type, size, pixels)
    S->>S: decode, EXIF-rotate, convert to RGB
    S->>E: detect faces + embeddings (resized copy)
    E-->>S: boxes, det scores, 512-d embeddings
    S->>G: match(embeddings, threshold)
    G-->>S: person_id + similarity or Unknown (one-to-one)
    S->>D: save image, thumbnail, analysis, faces (one transaction)
    S-->>A: analysis with faces
    A-->>B: 201 JSON
    B->>B: draw boxes in overlay, fill face list
```

### 1.2.1 ຂະບວນການຫຼັກ: ວິເຄາະວິດີໂອ (FR-019 … FR-021, ຫຼັງ MVP)

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API (POST /video-analyses)
    participant V as VideoService
    participant E as FaceEngine
    participant G as GalleryIndex
    participant D as SQLite + Files
    B->>A: multipart video
    A->>V: validate (type, size, duration ≤ 30 s)
    V->>V: decode with OpenCV; sample 1 frame per second
    loop each sampled frame
        V->>E: detect faces + embeddings (≤ 1600 px copy)
        E-->>V: boxes, det scores, 512-d embeddings
        V->>G: match(embeddings, threshold)
        G-->>V: person_id + similarity or Unknown
    end
    V->>V: aggregate per person (frames seen, best score, first/last ms)
    V->>D: save video, best crops, video analysis + people (one transaction)
    V-->>A: video analysis with people
    A-->>B: 201 JSON
    B->>B: play video, fill people list
```

### 1.2.2 ຂະບວນການຫຼັກ: session ກ້ອງສົດ (FR-022 … FR-025, ຫຼັງ MVP)

```mermaid
sequenceDiagram
    participant B as Browser (CameraView)
    participant A as API (/camera)
    participant W as CameraSessionService (thread)
    participant C as Reolink E1 Pro (RTSP + ONVIF)
    participant E as FaceEngine
    participant G as GalleryIndex
    participant D as SQLite
    B->>A: POST /camera/sessions
    A->>W: start worker (one active session)
    W->>C: open RTSP sub stream
    loop each camera frame
        W->>W: encode latest JPEG for MJPEG relay
    end
    B->>A: GET /camera/stream (MJPEG)
    A-->>B: multipart JPEG frames
    loop every VISAGE_CAMERA_DETECT_INTERVAL_SECONDS
        W->>E: detect + embed latest frame
        E-->>W: faces + 512-d embeddings
        W->>G: match(embeddings, threshold)
        G-->>W: person ids or Unknown
        W->>D: insert session_people on first sighting only (AD-30)
    end
    B->>A: GET /camera/sessions/{id} (poll every 2 s)
    A-->>B: people list + unknown counts
    B->>A: POST /camera/ptz (hold / release)
    A->>C: ONVIF ContinuousMove / Stop
    B->>A: POST /camera/sessions/{id}/stop
    A->>W: stop worker, join, release camera
    W->>D: ended_at, status = stopped
```

### 1.2.3 ຂະບວນການຫຼັກ: session ກ້ອງຄອມພິວເຕີ (FR-039, FR-040, ຫຼັງ MVP)

```mermaid
sequenceDiagram
    participant B as Browser (CameraView)
    participant A as API (/camera)
    participant W as CameraSessionService (thread)
    participant C as Webcam (OpenCV device index)
    participant E as FaceEngine
    participant G as GalleryIndex
    participant D as SQLite
    B->>A: POST /camera/sessions {source: "webcam", name?, category?}
    A->>W: start worker (one active session, source = webcam, no camera config)
    W->>C: open cv2.VideoCapture(VISAGE_WEBCAM_INDEX)
    loop each webcam frame
        W->>W: encode latest JPEG for MJPEG relay
    end
    B->>A: GET /camera/stream (MJPEG)
    A-->>B: multipart JPEG frames
    loop every VISAGE_CAMERA_DETECT_INTERVAL_SECONDS
        W->>E: detect + embed latest frame
        E-->>W: faces + 512-d embeddings
        W->>G: match(embeddings, threshold, category)
        G-->>W: person ids or Unknown
        W->>D: insert session_people on first sighting only (AD-30)
    end
    B->>A: GET /camera/sessions/{id} (poll every 2 s)
    A-->>B: people list + unknown counts + source
    Note over B: no PTZ buttons / arrow shortcuts for webcam
    B->>A: POST /camera/sessions/{id}/stop
    A->>W: stop worker, join, release webcam device
    W->>D: ended_at, status = stopped
```

### 1.2.4 ການແຕ້ມກອບອ້ອມ (FR-041, FR-042, ຫຼັງ MVP)

**ວິດີໂອ (AD-28)**
- ລະຫວ່າງ `_scan` ໃນ `VideoService`: ແຕ່ລະ frame ທີ່ສຸ່ມ (ຄ່າເລີ້ມຕົ້ນ 3 fps) ໃຫ້ບັນທຶກ `time_ms` ແລະ ກອບຂອງທຸກໃບໜ້າທີ່ກວດພົບ (ຫຼັງຕັດ `max_faces`) ພ້ອມ `person_id` (null = ບໍ່ຮູ້ຈັກ) ແລະ `similarity`.
- ກອບຈາກ engine ອ້າງອີງ frame ທີ່ຫຍໍ້ (≤ 1600 px); ຄູນດ້ວຍ `meta.width / frame_width` ແລະ `meta.height / frame_height` ແລ້ວ clamp ເປັນພິກເຊວຂອງວິດີໂອຕົ້ນສະບັບ.
- ບັນທຶກໃນ `video_frames` (ໜຶ່ງແຖວຕໍ່ frame ທີ່ສຸ່ມ, ລວມ frame ທີ່ບໍ່ມີກອບ) ແລະ `video_boxes` ໃນທຸລະກຳດຽວກັບ `video_analyses`/`video_people`; `video_analyses.width/height` ບັນທຶກຂະໜາດວິດີໂອຕົ້ນສະບັບ.
- `VideoView` ວາງ `<svg>` overlay ເທິງ `<video>` ດ້ວຍ `viewBox="0 0 width height"` ແລະ `preserveAspectRatio="xMidYMid meet"` ໃຫ້ກົງກັບ letterbox ຂອງຕົວຫຼິ້ນ; ເລືອກ frame ທີ່ສຸ່ມຫຼ້າສຸດທີ່ `time_ms ≤ currentTime*1000`; ອັບເດດເມື່ອ `timeupdate`/`seeked` ແລະ ທຸກ frame ຂະນະຫຼິ້ນດ້ວຍ `requestAnimationFrame` (ຢຸດ loop ເມື່ອ pause/ended/unmount). ການວິເຄາະໃໝ່ຫຼິ້ນແບບສຽງປິດອັດຕະໂນມັດ (`muted` + `play()`, ຖ້າ browser ບລັອກ ຜູ້ໃຊ້ກົດຫຼິ້ນເອງ, E-65); ການເປີດວິດີໂອເກົ່າບໍ່ຫຼິ້ນອັດຕະໂນມັດ.

**ກ້ອງສົດ (AD-29)**
- ທຸກຮອບການຮັບຮູ້ (ຄ່າເລີ້ມຕົ້ນ ~0.4 s) worker ສົ່ງລາຍການ overlay (ກອບ + ປ້າຍ + ສີ) ໃຫ້ `CameraStream.set_overlays(...)` ດ້ວຍພິກເຊວຂອງ frame ປັດຈຸບັນ.
- `CameraStream._publish` ແຕ້ມ overlay ໃສ່ **ສຳເນົາ** ຂອງ frame ກ່ອນ encode JPEG ສຳລັບ MJPEG ເທົ່ານັ້ນ; frame RGB ສຳລັບການຮັບຮູ້ບໍ່ຖືກແຕ້ມ. ກອບຄົງຢູ່ລະຫວ່າງຮອບ ແລະ ຖືກລ້າງເມື່ອສະຕຣີມຂາດ/ຢຸດ ຫຼື ຂະໜາດ frame ບໍ່ກົງ.
- ປ້າຍ: ຄົນຮູ້ຈັກ = `ຊື່ · XX%` (ສີຂຽວ), Unknown = `ບໍ່ຮູ້ຈັກ` (ສີແດງ). ແຕ້ມດ້ວຍ Pillow + ຟອນ TrueType ລາວທີ່ພົບໃນລະບົບ ຫຼື TTF ໃນ `frontend/public/fonts/` (`PhetsarathOT-Regular.ttf`, `NotoSerifLao-Regular.ttf`, `LaoUI.ttf`); ຖ້າບໍ່ພົບຟອນ ຕົກໄປ OpenCV `putText` (A-19, E-62).
- ບໍ່ມີ endpoint ຫຼືຖັນ DB ໃໝ່ສຳລັບກ້ອງ; Unknown ຍັງບໍ່ຖືກບັນທຶກ.

### 1.2.5 ການນຳທາງ 3 ໜ້າຕໍ່ເມນູ (FR-045, ຫຼັງ MVP)

- ແຕ່ລະເມນູຂອງ Analyze / Video / Camera ມີສາມເສັ້ນທາງ:
  - Analyze: `/analyze` (ລາຍການ + ຄົ້ນຫາ + ປຸ່ມ "ໃໝ່") → `/analyze/new` (ອັບໂຫຼດ) → `/analyses/:id` (ລາຍລະອຽດ, deep link ເດີມ).
  - Video: `/video` (ລາຍການ + ຄົ້ນຫາ + ປຸ່ມ "ໃໝ່") → `/video/new` (ອັບໂຫຼດ) → `/video/:id` (ລາຍລະອຽດ).
  - Camera: `/camera` (ປະຫວັດ session + ຄົ້ນຫາ + ປຸ່ມ "ໃໝ່") → `/camera/new` (session ສົດ: ແຫຼ່ງ, ຊື່, ຂອບເຂດ, ເລີ່ມ/ຢຸດ, MJPEG, PTZ) → `/camera/sessions/:id` (ລາຍລະອຽດ: ຄົນ, ຮູບ, CSV, ສືບຕໍ່, ລຶບ).
- ອັບໂຫຼດສຳເລັດ (Analyze/Video) → `router.push` ໄປໜ້າລາຍລະອຽດຂອງຜົນໃໝ່; ຢຸດ session ກ້ອງ → ໄປ `/camera/sessions/{id}`; ປຸ່ມ "ສືບຕໍ່" ເອີ້ນ continue ແລ້ວໄປ `/camera/new` (ໜ້ານັ້ນ resume session active ຜ່ານ `GET /camera/status` ເໝືອນເດີມ).
- ໜ້າລາຍລະອຽດມີປຸ່ມ **ລຶບ** ແລະ **ກັບໄປລາຍການ** (`/analyze`, `/video`, `/camera`); ລຶບສຳເລັດກັບໄປລາຍການ (ຮັກສາ query ຖ້າມີ, E-69).
- ເມນູໃນ header ຊີ້ໄປໜ້າລາຍການ ແລະ ຍັງເນັ້ນເມນູນັ້ນໃນເສັ້ນທາງຍ່ອຍ (prefix match ຕໍ່ເມນູ).
- ຄົ້ນຫາ (FR-046): `GET /analyses?query=`, `GET /video-analyses?query=`, `GET /camera/sessions?query=` — ຄົ້ນຫາ `original_filename` ຫຼື `camera_sessions.name` ແບບ case-insensitive substring; trim ຊ່ອງວ່າງ = ບໍ່ກັ່ນຕອງ; escape `%`/`_` ໃນ LIKE; ການແບ່ງໜ້າ ແລະ `total` ນັບສະເພາະທີ່ກົງກັບ query.

### 1.2.6 ຂະບວນການຫຼັກ: session ກ້ອງບຣາວເຊີ (FR-047, FR-048, ຫຼັງ MVP)

```mermaid
sequenceDiagram
    participant B as Browser (CameraNewView)
    participant A as API (/camera)
    participant M as CameraSessionManager
    participant E as FaceEngine
    participant G as GalleryIndex
    participant D as SQLite
    B->>B: getUserMedia({video: true}) → <video> ສົດ (secure context ຫຼື flag)
    B->>A: POST /camera/sessions {source: "browser", name?, category?}
    A->>M: start browser session (ບໍ່ເປີດ stream/thread; ໜຶ່ງ session active)
    loop ທຸກ ~0.4 s
        B->>B: canvas → JPEG (ກວ້າງ ≤ 640 px)
        B->>A: POST /camera/sessions/{id}/frame (multipart frame)
        A->>M: process_browser_frame(db, id, image)
        M->>E: detect + embed
        E-->>M: faces + 512-d embeddings
        M->>G: match(embeddings, threshold, category)
        G-->>M: person ids or Unknown
        M->>D: insert session_people ຄັ້ງທຳອິດດຽວ (AD-30)
        A-->>B: {width, height, boxes[]{x,y,w,h,label,known}}
        B->>B: SVG overlay ເທິງ <video>
    end
    B->>A: GET /camera/sessions/{id} (poll every 2 s)
    A-->>B: people list + unknown counts + source
    B->>A: POST /camera/sessions/{id}/stop
    M->>D: ended_at, status = stopped
```

- `source = browser` ບໍ່ເປີດ RTSP/webcam ແລະ ບໍ່ມີ worker thread; `CameraSessionManager._attach_browser` ໂຫຼດ state (cache ຄົນທີ່ເຄີຍເຫັນ, threshold, scope) ແລະ `process_browser_frame` ແລ່ນ `_recognize` ດຽວກັນກັບ worker ພາຍໃຕ້ `_frame_lock`; ບໍ່ມີ MJPEG (`/camera/stream` → 404 ສຳລັບ browser).
- ການສືບຕໍ່ session browser ເປີດ session ເດີມໂດຍບໍ່ເປີດກ້ອງຝັ່ງ server; ໜ້າ `/camera/new` ຂໍ `getUserMedia` ໃໝ່ ແລະ ເລີ່ມສົ່ງ frame ອີກຄັ້ງ.
- ຟອນປ້າຍໃນ overlay ໃຊ້ CSS ຂອງແອັບ (Noto Serif Lao); ບໍ່ມີການແຕ້ມຝັ່ງ backend.
- Secure context: `getUserMedia` ໃຊ້ໄດ້ເທິງ `https://` ຫຼື `localhost`; ສຳລັບ LAN HTTP ຜູ້ໃຊ້ເພີ່ມ `--unsafely-treat-insecure-origin-as-secure=<origin>` ໃນບຣາວເຊີຂອງຄອມພິວເຕີທີ່ເປີດເວັບ (A-21).

### 1.3 ການຕັດສິນອອກແບບຫຼັກ

| ID | ການຕັດສິນ | ເຫດຜົນ / ການແລກປ່ຽນ |
|---|---|---|
| AD-01 | ໃຊ້ **InsightFace `buffalo_s`** (SCRFD-500M detector + MobileFaceNet 512-d embeddings) ເທິງ **ONNX Runtime CPU**. | ເລືອກໃນ T-009: 20 ໜ້າໃນ ~1.4 s ທຽບກັບ ~14.7 s ຂອງ `buffalo_l` ເທິງເຄື່ອງທົດສອບ i5-2410M, ໃນຂະນະທີ່ການແຍກລະຫວ່າງຄົນດຽວກັນ ແລະ ຄົນຕ່າງກັນຍັງແຂງ (0.71 ທຽບກັບ ≤ 0.04). ນ້ຳໜັກທີ່ຝຶກມາແລ້ວແມ່ນສຳລັບການຄົ້ນຄວ້າທີ່ບໍ່ແມ່ນການຄ້າ, ເໝາະກັບໂຄງການສຶກສາ. ຖ້າຕິດຕັ້ງຍາກເທິງ Windows: `face_recognition` (dlib) ຫຼື `facenet-pytorch`. |
| AD-02 | **ເອນຈິນໜ້າຢູ່ຫຼັງ interface** (`FaceEngine`). | ຕອບສະໜອງ NFR-009; ຊ່ວຍໃຫ້ປຽບທຽບໂມເດລໃນການປະເມີນໄດ້. |
| AD-03 | ເກັບເອັມເບດດິງເປັນ **float32 BLOB ໃນ SQLite**; ຄົ້ນຫາດ້ວຍ **ຄວາມຄ້າຍຄື cosine ແບບ brute-force** ເທິງເມທຣິກ NumPy ທີ່ cache ໃນໜ່ວຍຄວາມຈຳ. | ຄັງຮູບນ້ອຍ (A-07); ບໍ່ຕ້ອງການ vector DB. Cache ຖືກສ້າງຄືນຫຼັງທຸກການປ່ຽນແປງຂອງຄັງຮູບ. ຕ້ອງການ **ຂະບວນການ backend ດຽວ**. |
| AD-04 | ເກັບຮູບໄວ້ເທິງ **ດິສ**, ເກັບພຽງເສັ້ນທາງໃນ DB. | ເຮັດໃຫ້ DB ນ້ອຍ ແລະ ໄວ; ລຶບງ່າຍ (NFR-004). |
| AD-05 | ຄຳຮ້ອງຂໍການວິເຄາະແບບ **synchronous** (ບໍ່ມີ job queue). | ເປົ້າໝາຍ ≤ 10 s (NFR-001); ງ່າຍກວ່າ. ທົບທວນຄືນສະເພາະເມື່ອເວລາບໍ່ຜ່ານ. |
| AD-06 | ບັນທຶກ bounding box ເປັນ **ພິກເຊວຂອງຮູບຕົ້ນສະບັບ**; frontend ປັບຂະໜາດໃນ SVG/canvas overlay. | ກອບຍັງກົງກັນໃນທຸກຂະໜາດການສະແດງ (NFR-007). |
| AD-07 | ການກວດຈັບແລ່ນເທິງສຳເນົາທີ່ປັບໃຫ້ດ້ານຍາວ ≤ 1600 px; ກອບຖືກແປງກັບຄືນ. | ຄວບຄຸມເວລາ inference (NFR-001). |
| AD-08 | ການຈັບຄູ່: ຕໍ່ບຸກຄົນໃຫ້ເອົາ **ຄວາມຄ້າຍຄືສູງສຸດ** ໃນບັນດາຮູບອ້າງອິງ; ຈາກນັ້ນ **greedy ໜຶ່ງຕໍ່ໜຶ່ງ** ພາຍໃນຮູບດຽວ. | ແກ້ Q-01 ແລະ E-04. |
| AD-09 | ຊື່ໂມເດລ ແລະ ຂີດຈຳກັດຖືກບັນທຶກໃນແຕ່ລະການວິເຄາະ. | NFR-011, ຜົນທີ່ສາມາດເຮັດຊ້ຳໄດ້. |
| AD-10 | schema ຖືກສ້າງຕອນເລີ່ມ (`create_all`) ໃນ MVP; ສາມາດເພີ່ມ Alembic ພາຍຫຼັງ. | ການຕິດຕັ້ງໜ້ອຍລົງສຳລັບໂຄງການນ້ອຍ. |
| AD-11 | SQLite pragmas: `foreign_keys=ON`, `journal_mode=WAL`. | ການລຶບ cascade ເຮັດວຽກ; ການອ່ານບໍ່ຖືກບລັອກຈາກການຂຽນ. |
| AD-12 | ໄຟລ໌ທີ່ອັບໂຫຼດຖືກເສີບຜ່ານ **static mount `/media`** ດ້ວຍຊື່ໄຟລ໌ UUID ແບບສຸ່ມ. | ງ່າຍສຳລັບການໃຊ້ໃນ localhost; ຜູ້ໃຊ້ບໍ່ສາມາດກຳນົດເສັ້ນທາງ (NFR-006). |
| AD-13 | ໂຫຼດ InsightFace ດ້ວຍ `allowed_modules=["detection", "recognition"]`. | ໂມເດລ landmark/genderage ບໍ່ຖືກໃຊ້ໂດຍ Visage ແລະ ເພີ່ມເວລາ latency ຕໍ່ໜ້າ (T-008). |
| AD-14 | ການວິເຄາະວິດີໂອໃຊ້ **ການສຸ່ມ 3 frame ຕໍ່ວິນາທີ** (ຄ່າເລີ້ມຕົ້ນ, ປັບໄດ້ຜ່ານ `VISAGE_VIDEO_SAMPLE_FPS`; ເດີມ 1 fps, ≤ 30 s) ແລະ ຜົນອອກເປັນ **ສະຫຼຸບຕໍ່ບຸກຄົນ**; ຄຳຮ້ອງຂໍເປັນ synchronous. [ສ່ວນ "ບໍ່ມີແຖວຕໍ່ frame" ຖືກປັບປຸງໂດຍ AD-28: ບັນທຶກກອບຕໍ່ frame ທີ່ສຸ່ມໃນ `video_frames`/`video_boxes`, ຍັງບໍ່ມີຮູບ frame ຫຼື tracking]. | ຄວບຄຸມເວລາ ≤ 30 s (NFR-013) ແລະ ຄວາມງ່າຍ; ບໍ່ມີ tracking ຫຼື ການເຂົ້າລະຫັດວິດີໂອໃໝ່; 3 fps ເຮັດໃຫ້ກອບລຽນກວ່າ 1 fps ໂດຍຍັງຢູ່ໃນງົບ 30 s. |
| AD-15 | ຖອດລະຫັດວິດີໂອດ້ວຍ **OpenCV (`opencv-python-headless`)**; ເກັບໄຟລ໌ເດີມໄວ້ຫຼິ້ນ. | ຮອງຮັບ MP4/WebM/MOV ໂດຍບໍ່ຕ້ອງ ffmpeg ພາຍນອກ; ບໍ່ re-encode (E-21). |
| AD-16 | ວິດີໂອສົດຖືກສົ່ງຜ່ານ backend ເປັນ **MJPEG** (`multipart/x-mixed-replace`); OpenCV ເປີດ RTSP ພຽງໜຶ່ງການເຊື່ອມຕໍ່ຕໍ່ session. | Browser ບໍ່ຫຼິ້ນ RTSP ໂດຍກົງ; ບໍ່ຕ້ອງ WebRTC/HLS ຫຼື ffmpeg; ຄວບຄຸມການເຊື່ອມຕໍ່ກ້ອງໄດ້ຈາກຈຸດດຽວ. |
| AD-17 | Pan/tilt ໃຊ້ **ONVIF `ContinuousMove`/`Stop`** ດ້ວຍ WS-Security UsernameToken (`httpx` + `hashlib`); ປຸ່ມແບບກົດຄ້າງ. | ກວດກັບກ້ອງຈິງແລ້ວ: ຮອງຮັບ velocity −1..1 ແຕ່ບໍ່ມີ home/position feedback; ບໍ່ຕ້ອງ dependency ໃໝ່. |
| AD-18 | ບໍ່ບັນທຶກ Unknown; ໜຶ່ງແຖວຕໍ່ຄົນຕໍ່ session. ຮູບຕັດຂອງຄົນທີ່ຖືກຮັບຮູ້ຖືກເກັບຕາມ AD-23. [ສ່ວນການ upsert/ອັບເດດແຖວຖືກປ່ຽນແປງໂດຍ AD-30: ບັນທຶກຄັ້ງທຳອິດດຽວ.] | ຫຼຸດຂໍ້ມູນສ່ວນຕົວ ແລະ ຂະໜາດ storage; ຕອບ FR-024. |
| AD-19 | ການສືບຕໍ່ session **ເປີດແຖວເດີມຄືນ** (`status='active'`, `ended_at=NULL`, id/ຊື່ເດີມ); ແຖວ `session_people` ເດີມຄົງຢູ່ ແລະ ການ upsert ສືບຕໍ່ `last_seen`/`sightings`. | ຜູ້ໃຊ້ເລືອກຮູບແບບນີ້; ປະຫວັດສະແດງໜຶ່ງແຖວຕໍ່ session ແລະ ບໍ່ຕ້ອງຕາຕະລາງເຊື່ອມຕໍ່ໃໝ່. |
| AD-20 | CSV ຖືກສ້າງຝັ່ງ backend ດ້ວຍ module `csv` (UTF-8 + BOM, ຫົວຕາຕະລາງອັງກິດ) ແລະ ດາວໂຫຼດຈາກ endpoint ຂອງ session. | ເປີດໃນ Excel ໄດ້ພ້ອມຊື່ລາວ; ບໍ່ຕ້ອງ dependency ໃໝ່; ບໍ່ມີ Unknown ເພາະບໍ່ຖືກບັນທຶກ. |
| AD-21 | ການຕັ້ງຄ່າກ້ອງ (IP, user, password) ເກັບໃນຕາຕະລາງ `settings` ດ້ວຍກະແຈ `camera_ip`, `camera_user`, `camera_password`; `VISAGE_CAMERA_*` ເປັນຄ່າເລີ່ມຕົ້ນຄັ້ງທຳອິດ. API ບໍ່ສົ່ງ password ກັບ (ພຽງ `password_set`) ແລະ ບໍ່ log. | ຜູ້ໃຊ້ຕ້ອງການຕັ້ງຄ່າໃນໜ້າໂດຍບໍ່ແກ້ `.env`; DB ທ້ອງຖິ່ນ ແລະ ບໍ່ມີ migration ໃໝ່ (ກະແຈໃນ `settings`). |
| AD-22 | ທາງລັດຄີບອດ PTZ: `keydown`/`keyup` ຂອງ ArrowUp/Down/Left/Right ເທິງ `window` ຂະນະ session active; ບໍ່ຮັບເມື່ອ focus ຢູ່ input/textarea; ປຸ່ມທີ່ກົງກັນເນັ້ນດ້ວຍ state `pressed`. | ຄວບຄຸມໄວຂຶ້ນໂດຍບໍ່ຕ້ອງກົດປຸ່ມ; ໃຊ້ state ດຽວກັນກັບ pointer ເພື່ອໃຫ້ການເນັ້ນສອດຄ່ອງ. |
| AD-23 | ເກັບ **ໜຶ່ງຮູບຕັດ** ຕໍ່ຄົນທີ່ຖືກຮັບຮູ້ຕໍ່ session ທີ່ຄະແນນສູງສຸດ; ແທນເມື່ອຄະແນນດີຂຶ້ນ (ລຶບໄຟລ໌ເກົ່າ), ເກັບໃນ `sessions/{session_id}/`; Unknown ບໍ່ເກັບ; ລຶບພ້ອມ session, ຄົງຢູ່ເມື່ອລຶບບຸກຄົນ. [ການແທນເມື່ອຄະແນນດີຂຶ້ນຖືກປ່ຽນແປງໂດຍ AD-30: ຮູບຕັດ/frame ມາຈາກຄັ້ງທຳອິດເທົ່ານັ້ນ.] | ຜູ້ໃຊ້ຕ້ອງການກວດສອບຜົນ; ຈຳກັດໜຶ່ງໄຟລ໌ຕໍ່ຄົນເພື່ອຄວບຄຸມຂະໜາດ ແລະ ຄວາມເປັນສ່ວນຕົວ. |
| AD-24 | ຄຽງກັບຮູບຕັດ, ເກັບ **frame ເຕັມ** ຂອງກ້ອງໃນເວລາຄະແນນສູງສຸດ (`frame_path`); ທັງສອງໄຟລ໌ແທນພ້ອມກັນ ແລະ ລຶບພ້ອມ session. | ຜູ້ໃຊ້ຕ້ອງການເຫັນສະພາບລອບຂອງ frame; ຍອມຮັບວ່າອາດມີຄົນອື່ນຢູ່ພາບຫຼັງ (A-15). |
| AD-25 | ໝວດຢູ່ໃນຕາຕະລາງ `categories` (`key` ຄົງທີ່, `name` ສະແດງແກ້ໄດ້); `persons.category` ເກັບ `key` (ບໍ່ມີ CHECK ຫຼັງ migration) ແລະ service ກວດວ່າ key ມີຢູ່. ປ່ຽນຊື່ພຽງ `name`; ລຶບໄດ້ສະເພາະໝວດທີ່ບໍ່ມີຄົນໃຊ້. | ຮັກສາ key ເດີມ (`artist`, `football_player`, `other`) ໃຫ້ຂໍ້ມູນ/API ບໍ່ປ່ຽນ; ຜູ້ໃຊ້ແກ້ຊື່ສະແດງໄດ້ໂດຍບໍ່ຕ້ອງອັບເດດບຸກຄົນ. |
| AD-26 | ຂອບເຂດໝວດ (Phase 22): `POST /analyses`, `POST /video-analyses` ແລະ `POST /camera/sessions` ຮັບ `category?` (key ໝວດ); ວ່າງ/ບໍ່ສົ່ງ = ໝວດທັງໝົດ. `GalleryIndex` ເກັບ key ຂອງແຕ່ລະຮູບອ້າງອິງ ແລະ ກັ່ນຕອງຖັນຕອນ `match()`; ບັນທຶກ scope ເປັນ `category_used` (NULL = ທັງໝົດ) ໃນ `analyses`, `video_analyses`, `camera_sessions`. | ໜຶ່ງ cache ຮັບທຸກ scope ໄດ້; ຜົນເກົ່າຍັງສະແດງ scope ທີ່ໃຊ້ເຊັ່ນ `threshold_used` (E-12); ການສືບຕໍ່ session ໃຊ້ scope ເດີມ (FR-038). |
| AD-27 | ກ້ອງຄອມພິວເຕີ (Phase 23): ໃຊ້ **ໜ້າ "ກ້ອງ" ດຽວກັນ** ກັບໂຕເລືອກແຫຼ່ງ (`source` = `reolink` ຄ່າເລີ້ມຕົ້ນ ຫຼື `webcam`). webcam ຖືກເປີດດ້ວຍ OpenCV ຝັ່ງ backend (`cv2.VideoCapture(index)`; ເທິງ Windows ລອງ `CAP_DSHOW` ກ່ອນແລ້ວ fallback default) ແລະ ໃຊ້ຕົວອ່ານ/worker/MJPEG/ການຮັບຮູ້/ການເກັບຮູບດຽວກັນ; `source` ຖືກບັນທຶກໃນ `camera_sessions` ແລະ ການສືບຕໍ່ໃຊ້ແຫຼ່ງເດີມ; webcam ບໍ່ມີ ONVIF/PTZ ແລະ ບໍ່ຕ້ອງການການຕັ້ງຄ່າ Reolink. | ຜູ້ໃຊ້ເລືອກໜ້າດຽວກັນ; ບໍ່ຕ້ອງ dependency ໃໝ່ (OpenCV ມີແລ້ວ); ບໍ່ສຳເນົາ UI/ປະຫວັດ session; ເຄື່ອງແລ່ນ localhost ດຽວ ຈຶ່ງເປີດ webcam ຂອງເຄື່ອງໄດ້ໂດຍກົງ. |
| AD-28 | ກອບອ້ອມວິດີໂອ (Phase 24): ເກັບກອບຕໍ່ frame ທີ່ສຸ່ມໃນຕາຕະລາງໃໝ່ `video_frames` ແລະ `video_boxes` (ພິກເຊວຂອງວິດີໂອຕົ້ນສະບັບ; `video_boxes.person_id` FK `ON DELETE SET NULL`); `video_analyses` ເພີ່ມ `width`/`height` (NULL ສຳລັບແຖວເກົ່າ); ສະແດງດ້ວຍ SVG overlay ເທິງ `<video>` ຕາມເວລາຫຼິ້ນ, ບໍ່ re-encode ວິດີໂອ. | ຜູ້ໃຊ້ເລືອກ overlay ໃນ browser; ວິດີໂອເດີມຍັງຫຼິ້ນໄດ້ ແລະ ບໍ່ເພີ່ມໄຟລ໌; ກອບຖືກລຶບ cascade ພ້ອມການວິເຄາະ; ແຖວເກົ່າສະແດງບໍ່ມີ overlay (E-56). |
| AD-29 | ກອບອ້ອມກ້ອງສົດ (Phase 24): worker ສົ່ງ overlay ຫຼ້າສຸດໃຫ້ `CameraStream`; `_publish` ແຕ້ມກອບ/ປ້າຍໃສ່ສຳເນົາ frame ກ່ອນ encode JPEG MJPEG (frame RGB ສຳລັບການຮັບຮູ້ບໍ່ປ່ຽນ); ປ້າຍລາວດ້ວຍ Pillow + ຟອນ TrueType ລາວ (Phetsarath OT/Noto Serif Lao ໃນລະບົບ ຫຼື TTF ໃນ `frontend/public/fonts/`), fallback OpenCV `putText`. | ຜູ້ໃຊ້ເລືອກແຕ້ມໃສ່ MJPEG; ໃຊ້ໄດ້ທັງ Reolink ແລະ webcam ດ້ວຍໂຄດດຽວ; ບໍ່ມີ endpoint/DB ໃໝ່ ແລະ ບໍ່ກະທົບການຈັບຄູ່; ປ້າຍທີ່ມີພາສາລາວຕ້ອງຟອນ (A-19). |
| AD-30 | ບັນທຶກຄັ້ງທຳອິດໃນ session ກ້ອງ (Phase 25): worker cache `_seen_people` (person_id → ຊື່, ຄະແນນ) ຈາກແຖວ `session_people` ຕອນ attach; ການຈັບຄູ່ຄັ້ງທຳອິດເທົ່ານັ້ນທີ່ສ້າງແຖວ (first_seen = last_seen, sightings = 1, ຄະແນນ/ຮູບຕັດ/frame ຄັ້ງທຳອິດ); ຮອບຕໍ່ໄປຂອງຄົນທີ່ເຄີຍເຫັນແຕ້ມ overlay ດ້ວຍຄ່າ cache ແລະ ຂ້າມ DB/ໄຟລ໌; ບຸກຄົນໃໝ່ຍັງບັນທຶກຄັ້ງທຳອິດ; continue ໂຫຼດ cache ຈາກແຖວເດີມ. | ຜູ້ໃຊ້ຕ້ອງການໃຫ້ແຕ່ລະຄົນຖືກຮັບຮູ້/ບັນທຶກພຽງຄັ້ງທຳອິດ; ບໍ່ມີການຂຽນໄຟລ໌/DB ຊ້ຳໆ ແລະ ຂໍ້ມູນ session ຄົງທີ່; supersede ສ່ວນອັບເດດຂອງ AD-18/AD-23. |
| AD-31 | ຄວາມລຽນຂອງກອບ (Phase 26): ຄ່າເລີ້ມຕົ້ນໃໝ່ `VISAGE_VIDEO_SAMPLE_FPS=3` ແລະ `VISAGE_CAMERA_DETECT_INTERVAL_SECONDS=0.4`; `VideoView` ອັບເດດ overlay ດ້ວຍ `requestAnimationFrame` ຂະນະຫຼິ້ນ (ບໍ່ແມ່ນພຽງ `timeupdate`) ແລະ ຫຼິ້ນອັດຕະໂນມັດແບບສຽງປິດສຳລັບການວິເຄາະໃໝ່ (`muted` + `play()`, ລົ້ມເຫຼວໄດ້ຢ່າງປອດໄພ). | ສົມດຸນຄວາມລຽນກັບ CPU: 3 fps ວິດີໂອ ~90 inference/30 s (≤ 30 s), 0.4 s ກ້ອງ ~2.5 ຮອບ/ວິນາທີ ແລະ ຍັງ ≥ 8 fps MJPEG; autoplay ສຽງປິດຜ່ານນະໂຍບາຍ browser. | ໃຊ້ **ໜ້າ "ກ້ອງ" ດຽວກັນ** ກັບໂຕເລືອກແຫຼ່ງ (`source` = `reolink` ຄ່າເລີ້ມຕົ້ນ ຫຼື `webcam`). webcam ຖືກເປີດດ້ວຍ OpenCV ຝັ່ງ backend (`cv2.VideoCapture(index)`; ເທິງ Windows ລອງ `CAP_DSHOW` ກ່ອນແລ້ວ fallback default) ແລະ ໃຊ້ຕົວອ່ານ/worker/MJPEG/ການຮັບຮູ້/ການເກັບຮູບດຽວກັນ; `source` ຖືກບັນທຶກໃນ `camera_sessions` ແລະ ການສືບຕໍ່ໃຊ້ແຫຼ່ງເດີມ; webcam ບໍ່ມີ ONVIF/PTZ ແລະ ບໍ່ຕ້ອງການການຕັ້ງຄ່າ Reolink. | ຜູ້ໃຊ້ເລືອກໜ້າດຽວກັນ; ບໍ່ຕ້ອງ dependency ໃໝ່ (OpenCV ມີແລ້ວ); ບໍ່ສຳເນົາ UI/ປະຫວັດ session; ເຄື່ອງແລ່ນ localhost ດຽວ ຈຶ່ງເປີດ webcam ຂອງເຄື່ອງໄດ້ໂດຍກົງ. |

| AD-32 | ໂຄງສ້າງ 3 ໜ້າຕໍ່ເມນູ (Phase 27): ແຕ່ລະເມນູ Analyze/Video/Camera ແຍກເປັນ **ລາຍການ → ສ້າງໃໝ່ → ລາຍລະອຽດ** ດ້ວຍເສັ້ນທາງໃນ §1.2.5; ປຸ່ມ "ໃໝ່" ແລະ "ກັບໄປລາຍການ" ໃນທຸກເມນູ; ຝ່າຍຫຼັງ `/analyses/:id` ຍັງຄົງເດີມ. | ສອດຄ່ອນ ແລະ ຂະຫຍາຍງ່າຍ; ແຕ່ລະຜົນມີ URL ຂອງຕົນ; ກົດ "ປະຫວັດຢູ່ລຸ່ມໜ້າ" ເດີມ (2026-12-11) ຖືກປ່ຽນແປງຕາມຄຳຂໍຜູ້ໃຊ້; ຕ້ອງແບ່ງ component ລາຍການ/ຄົ້ນຫາເພື່ອບໍ່ສຳເນົາ UI. |
| AD-33 | ການຄົ້ນຫາປະຫວັດຝັ່ງ backend (Phase 27): ເພີ່ມ query param `query?` (string, ≤ 100, trim; ວ່າງ = ບໍ່ກັ່ນຕອງ) ໃນ `GET /analyses`, `GET /video-analyses`, `GET /camera/sessions`; ຄົ້ນຫາ `original_filename`/`name` ດ້ວຍ case-insensitive LIKE ແລະ escape `%`/`_`, ຮ່ວມກັບ pagination ເດີມ. | ຄົ້ນຫາທັງຖານບໍ່ແມ່ນພຽງໜ້າທີ່ໂຫຼດ; ຮູບແບບ response ບໍ່ປ່ຽນ; ຄົ້ນຫາຕາມຊື່ບຸກຄົນ/ວັນທີ ຢູ່ນອກຂອບເຂດ (A-20). |
| AD-34 | **ກ້ອງບຣາວເຊີ (Phase 29)**: ແຫຼ່ງ `source = browser` ທີສາມ; ໜ້າເວັບຂໍກ້ອງດ້ວຍ `getUserMedia` ແລະ ສົ່ງ frame JPEG (≤ 640 px, ທຸກ ~0.4 s) ຜ່ານ `POST /camera/sessions/{id}/frame`; backend ບໍ່ເປີດ stream/thread ແລະ ແລ່ນ `_recognize` ດຽວກັນ (first-sighting, cache, scope, ຮູບຕັດ/frame); ຕອບ overlay ເປັນ JSON ໃຫ້ browser ແຕ້ມ SVG ເທິງ `<video>`; ບໍ່ມີ MJPEG/PTZ; ສືບຕໍ່ session ໂດຍບໍ່ເປີດກ້ອງຝັ່ງ server; LAN HTTP ຕ້ອງເປີດ browser flag (A-21). | ໃຊ້ກ້ອງຂອງຄອມພິວເຕີທີ່ເປີດເວັບໄດ້ໂດຍບໍ່ຕ້ອງ dependency ໃໝ່ (WebRTC/HTTPS); ໃຊ້ຮ່ວມ DB/ປະຫວັດ/CSV ເດີມ; ຂໍ້ຈຳກັດ: ຕ້ອງ secure context ຫຼື flag, ບໍ່ມີ PTZ, ການຮັບຮູ້ເປັນແບບ request/response ຕໍ່ frame. |

### 1.4 ລາຍການເທັກໂນໂລຊີ

| ຊັ້ນ | ທາງເລືອກ |
|---|---|
| ສ່ວນໜ້າ | Vue 3 (Composition API), Vite, TypeScript, Vue Router, Pinia, `fetch`/Axios, CSS ທຳມະດາ (ຫຼື Tailwind), Vitest |
| ສ່ວນຫຼັງ | Python 3.11+, FastAPI, Uvicorn (1 worker), Pydantic v2, pydantic-settings, SQLAlchemy 2.0, Pillow, NumPy, onnxruntime, insightface, opencv-python-headless, python-multipart, pytest, httpx |
| ຂໍ້ມູນ | ໄຟລ໌ SQLite + ໂຟນເດີທ້ອງຖິ່ນ |
| ເຄື່ອງມື | Ruff, Black (ທາງເລືອກ), ESLint, Prettier, Git |

---

## 2. ໜ້າທີ່ຂອງອົງປະກອບ

### 2.1 ສ່ວນໜ້າ (Vue 3)

| ອົງປະກອບ | ໜ້າທີ່ | FRs |
|---|---|---|
| `AnalyzeListView` | ໜ້າລາຍການຂອງ Analyze (`/analyze`): ປະຫວັດ + ຊ່ອງ/ປຸ່ມຄົ້ນຫາ + ປຸ່ມ "ໃໝ່" → `/analyze/new`; ເປີດລາຍການ → `/analyses/:id`. | 015, 045, 046 |
| `AnalyzeNewView` | ໜ້າອັບໂຫຼດ ແລະ ວິເຄາະ (`/analyze/new`): ຕົວອັບໂຫຼດ + ໂຕເລືອກຂອບເຂດໝວດ; ສຳເລັດ → ໄປ `/analyses/:id`. | 001–007, 037, 045 |
| `ImageUploader` | ເລືອກໄຟລ໌ / ລາກ-ວາງ, ກວດປະເພດ ແລະ ຂະໜາດເບື້ອງຕົ້ນຝ່າຍລູກຄ້າ, ສະຖານະກຳລັງໂຫຼດ. | 001, 002 |
| `FaceOverlay` | ແຕ້ມຮູບ; ກອບ ແລະ ປ້າຍຖືກເຊື່ອງໄວ້ຈົນກວ່າຈະ hover/focus ແຖວ ຫຼື ພື້ນທີ່ໜ້າ, ຫຼື ເປີດ toggle "ສະແດງກອບທັງໝົດ"; ຄລິກເພື່ອເລືອກ. | 004, 006 |
| `FaceList` | ລາຍການໜ້າຂ້າງທີ່ມີຊື່, ຄະແນນ ແລະ ການກະທຳ (ກຳນົດ, ແກ້ໄຂ). | 006, 013, 014 |
| `AssignFaceDialog` | ເລືອກບຸກຄົນທີ່ມີຢູ່ ຫຼື ສ້າງໃໝ່; ຊ່ອງ "Add as reference"; "Mark Unknown". | 013, 014 |
| `PersonsView` | ລາຍຊື່/ຄົ້ນຫາ/ກັ່ນຕອງບຸກຄົນ; ປຸ່ມສ້າງ. | 008, 010 |
| `PersonDetailView` | ແກ້ໄຂບຸກຄົນ, ສະແດງ/ເພີ່ມ/ລຶບຮູບອ້າງອິງ, ລຶບບຸກຄົນ. | 009, 011, 012 |
| `PersonForm`, `ReferenceUploader` | ແບບຟອມທີ່ມີການກວດສອບ ແລະ ສະແດງຜົນຕໍ່ໄຟລ໌; ໝວດໂຫຼດຈາກ API. | 008, 009, 036 |
| `CategoryManager` | ຈັດການໝວດໃນໜ້າການຕັ້ງຄ່າ: ລາຍການ + ຈຳນວນຄົນ, ເພີ່ມ, ປ່ຽນຊື່, ລຶບ (ບລັອກຖ້າໃຊ້ຢູ່). | 035 |
| `CategoryScopeSelect` | ເລືອກ "ໝວດທັງໝົດ" ຫຼື ໝວດໜຶ່ງ ສຳລັບການຈັບຄູ່; ໃຊ້ຮ່ວມໃນ Analyze, Video ແລະ Camera. | 037, 038 |
| `AnalysisDetailView` | ໜ້າລາຍລະອຽດ (`/analyses/:id` ແລະ deep link): overlay ດຽວກັນ, ການລຶບ ແລະ ປຸ່ມ "ກັບໄປລາຍການ" → `/analyze`. | 016, 017, 045 |
| `VideoListView` | ໜ້າລາຍການຂອງ Video (`/video`): ປະຫວັດ + ຄົ້ນຫາ + ປຸ່ມ "ໃໝ່" → `/video/new`; ເປີດ → `/video/:id`. | 021, 045, 046 |
| `VideoNewView` | ໜ້າອັບໂຫຼດວິດີໂອ (`/video/new`): ຕົວອັບໂຫຼດ + ໂຕເລືອກຂອບເຂດໝວດ; ສຳເລັດ → ໄປ `/video/:id`. | 019–020, 037, 045 |
| `VideoDetailView` | ໜ້າລາຍລະອຽດ (`/video/:id`): ເຄື່ອງຫຼິ້ນ + SVG overlay ກອບອ້ອມ/ປ້າຍຕາມເວລາຫຼິ້ນ (ອັບເດດດ້ວຍ rAF) + ຫຼິ້ນອັດຕະໂນມັດສຽງປິດສຳລັບການວິເຄາະໃໝ່ + ລາຍຊື່ບຸກຄົນ/Unknown + ປຸ່ມລຶບ ແລະ "ກັບໄປລາຍການ". | 021, 041, 044, 045 |
| `CameraListView` | ໜ້າລາຍການ session ກ້ອງ (`/camera`): ປະຫວັດ + ຄົ້ນຫາ + ປຸ່ມ "ໃໝ່" → `/camera/new`; ເປີດ → `/camera/sessions/:id`; ສືບຕໍ່/ລຶບ/CSV ຕາມເດີມ. | 027, 028, 032, 045, 046 |
| `CameraNewView` | ໜ້າສ້າງ session ກ້ອງສົດ (`/camera/new`, resume session active ຜ່ານ `/camera/status`): ແຫຼ່ງກ້ອງ (`reolink`/`webcam`/`browser`), ຊື່, ຂອບເຂດ, ສະຫຼຸບການຕັ້ງຄ່າ (Reolink), ເລີ່ມ/ຢຸດ, MJPEG ຫຼື `<video>` ບຣາວເຊີ + SVG overlay, PTZ + ຄີບອດ (Reolink ເທົ່ານັ້ນ), ລາຍຊື່ສົດ; ຢຸດ → ໄປ `/camera/sessions/:id`. browser ສົ່ງ frame ທຸກ ~0.4 s ແລະ ຢຸດ track ເມື່ອ unmount. | 022–025, 030–031, 038–040, 045, 047–048 |
| `CameraDetailView` | ໜ້າລາຍລະອຽດ session (`/camera/sessions/:id`): ລາຍຊື່ບຸກຄົນ, ຮູບຕັດ/thumbnail, CSV, ສືບຕໍ່ (ເອີ້ນ continue ແລ້ວໄປ `/camera/new`), ລຶບ ແລະ "ກັບໄປລາຍການ". | 027–029, 032–034, 040, 045 |
| `SettingsView` | ແກ້ໄຂຂີດຈຳກັດການຈັບຄູ່; ບັນຈຸ `CameraConfigForm`; ສະແດງຄຳປະກາດດ້ານຈັນຍາບັນ. | 018, 030, NFR-005 |
| `CameraConfigForm` | ຟອມ IP/user/password ຂອງກ້ອງ (password write-only, `password_set`). | 030 |
| `ConfirmDialog`, `ToastHost` | ການຢືນຢັນ ແລະ ຂໍ້ຄວາມຜິດພາດ/ສຳເລັດທີ່ໃຊ້ຮ່ວມ. | 012, 017 |
| ໄຄເລນ `api/` | ໜຶ່ງໂມດູນຕໍ່ໜຶ່ງຊັບພະຍາກອນ; ແປງລະຫັດຂໍ້ຜິດພາດເປັນຂໍ້ຄວາມ. | ທັງໝົດ |
| ຄັງຂໍ້ມູນ Pinia | `persons`, `analyses`, `settings`; cache ແລະ ສະຖານະກຳລັງໂຫຼດ/ຂໍ້ຜິດພາດ. | ທັງໝົດ |

### 2.2 ສ່ວນຫຼັງ (FastAPI)

| ຊັ້ນ / ໂມດູນ | ໜ້າທີ່ |
|---|---|
| **Routers** (`api/v1/*`) | HTTP ເທົ່ານັ້ນ: ແຍກອິນພຸດ, ເອີ້ນ service, ສ້າງຮູບຮ່າງການຕອບສະໜອງ, ແປງຂໍ້ຜິດພາດ. ບໍ່ມີໂລຈິກທຸລະກິດ. |
| **Schemas** (Pydantic) | ກວດສອບ request/response ແລະ ເອກະສານ OpenAPI. |
| **AnalysisService** | ປະສານງານ ການກວດສອບການອັບໂຫຼດ → engine → matching → ການເກັບ; ແກ້ໄຂປ້າຍ; ການລຶບ. |
| **VideoService** | ກວດສອບວິດີໂອ, ຖອດລະຫັດ, ສຸ່ມ frame 3 fps (ຄ່າເລີ້ມຕົ້ນ), ເອີ້ນ engine + matching, ລວມຜົນຕໍ່ບຸກຄົນ, ບັນທຶກກອບອ້ອມຕໍ່ frame ໃນ `video_frames`/`video_boxes` (AD-28), ບັນທຶກ/ລຶບ. |
| **CameraService** | ເປີດ RTSP (Reolink) ຫຼື webcam (OpenCV device index), ອ່ານ frame, ແຕ້ມ overlay ກອບອ້ອມ/ປ້າຍໃສ່ສຳເນົາ frame ກ່ອນ encode JPEG MJPEG (AD-29), ເຊື່ອມຕໍ່ຄືນ (Reolink), ແລະ ສົ່ງ ONVIF `ContinuousMove`/`Stop` (Reolink). |
| **CameraSessionService** | ຄຸ້ມຄອງ thread ຂອງ session, ການຮັບຮູ້ຕາມໄລຍະ, ສົ່ງ overlay ກອບ/ປ້າຍໃຫ້ `CameraStream` ທຸກຮອບ (AD-29), ບັນທຶກ `session_people` ຄັ້ງທຳອິດດຽວ ແລະ cache ຄົນທີ່ເຄີຍເຫັນ (AD-30), ຮູບຕັດ + frame ຄັ້ງທຳອິດ, ສະຖານະ live, ການຢຸດ/ປ່ອຍກ້ອງ, ປະຫວັດ, ການສືບຕໍ່ session ເດີມ ແລະ ການສ້າງ CSV; ອ່ານການຕັ້ງຄ່າກ້ອງຈາກ DB ສະເພາະແຫຼ່ງ `reolink`; ບັນທຶກ/ໃຊ້ `source` ຂອງ session (AD-27); ສຳລັບ `browser` ບໍ່ມີ stream/thread — ປະມວນຜົນ frame ທີ່ສົ່ງມາດ້ວຍ `_recognize` ດຽວກັນ (AD-34). |
| **CameraConfigService** | ອ່ານ/ຂຽນ `camera_ip`, `camera_user`, `camera_password` ໃນ `settings`; ລະຫັດຜ່ານ write-only. |
| **PersonService** | CRUD ບຸກຄົນ ແລະ ຮູບອ້າງອິງ; ກວດສອບ "ໜ້າພໍດີໜຶ່ງໜ້າ" ແລະ ໝວດທີ່ມີຢູ່; ໂຫຼດດັດຊະນີຄັງຮູບໃໝ່. |
| **CategoryService** | CRUD ໝວດ: ລາຍການ + ຈຳນວນຄົນ, ສ້າງ key ໃໝ່, ປ່ຽນຊື່ສະແດງ, ລຶບແບບບລັອກຖ້າມີຄົນໃຊ້. |
| **FaceEngine** (interface) + `InsightFaceEngine` | ໂຫຼດໂມເດລຄັ້ງດຽວຕອນເລີ່ມ; `detect_and_embed(image)` ສົ່ງກອບ, ຄະແນນ, ເອັມເບດດິງ. |
| **GalleryIndex** | ຖືເມທຣິກເອັມເບດດິງ, ID ບຸກຄົນ ແລະ key ໝວດ; `match()` ດ້ວຍຂີດຈຳກັດ, ຂອບເຂດໝວດ ແລະ ໂລຈິກໜຶ່ງຕໍ່ໜຶ່ງ; `invalidate()` ເມື່ອຄັງຮູບປ່ຽນ. |
| **StorageService** | ບັນທຶກ/ລຶບໄຟລ໌ຮູບ ແລະ ຮູບຫຍໍ້ດ້ວຍຊື່ UUID; ສ້າງ URL; ລຶບທີ່ຕົກຄ້າງເມື່ອ rollback. |
| **SettingsService** | ອ່ານ/ຂຽນການຕັ້ງຄ່າ (ຂີດຈຳກັດ) ພ້ອມກວດຊ່ວງຄ່າ. |
| **Models** (SQLAlchemy) | ການແມັບຕາຕະລາງ ແລະ ຂໍ້ຈຳກັດ. |
| **core/** | ການຕັ້ງຄ່າ (`.env`), logging ພ້ອມເວລາຄຳຮ້ອງຂໍ, ຄລາສຂໍ້ຜິດພາດ ແລະ ຕົວຈັດການ. |
| **db/** | Engine, dependency ສຳລັບ session, ການເລີ່ມຕົ້ນ ແລະ SQLite pragmas. |

### 2.3 ກົດລະບຽບທີ່ໃຊ້ຮ່ວມ
- ການຂຽນທັງໝົດໄປຍັງ DB ແລະ ດິສຜ່ານ service; ຄວາມລົ້ມເຫຼວຈະ rollback ທຸລະກຳ ແລະ ລຶບໄຟລ໌ບາງສ່ວນ (NFR-010).
- Inference ໃຊ້ CPU ໜັກ, ດັ່ງນັ້ນ endpoint ທີ່ແລ່ນມັນຈະເປັນຟັງຊັນທຳມະດາ (ບໍ່ແມ່ນ async) ແລະ ແລ່ນໃນ thread pool ຂອງ FastAPI.
- ຂໍ້ຜິດພາດໃຊ້ຮູບຮ່າງ JSON ດຽວ: `{ "error": { "code", "message", "details?" } }`.

---

## 3. ໂຄງສ້າງໂຟນເດີ

```
visage/
├── README.md
├── .gitignore                    # storage/, .env, node_modules, models
├── docs/
│   ├── requirements.md
│   ├── architecture.md
│   └── task.md
├── backend/
│   ├── requirements.txt          # or pyproject.toml
│   ├── .env.example
│   ├── app/
│   │   ├── main.py               # app factory, lifespan (load model, init DB), CORS, static mount
│   │   ├── core/
│   │   │   ├── config.py         # settings from .env
│   │   │   ├── logging.py
│   │   │   └── errors.py         # domain errors + handlers
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   ├── session.py        # engine, pragmas, get_db
│   │   │   └── init_db.py        # create_all + seed settings
│   │   ├── models/
│   │   │   ├── person.py
│   │   │   ├── reference_image.py
│   │   │   ├── analysis.py
│   │   │   ├── face.py
│   │   │   ├── video.py              # video_analyses + video_people (Phase 11)
│   │   │   ├── camera.py             # camera_sessions + session_people (Phase 12)
│   │   │   ├── category.py           # categories (Phase 21)
│   │   │   └── setting.py
│   │   ├── schemas/
│   │   │   ├── person.py
│   │   │   ├── analysis.py
│   │   │   ├── video.py
│   │   │   ├── camera.py
│   │   │   ├── category.py
│   │   │   ├── setting.py
│   │   │   └── common.py         # error shape, pagination
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   ├── router.py
│   │   │   └── v1/
│   │   │       ├── health.py
│   │   │       ├── persons.py
│   │   │       ├── analyses.py
│   │   │       ├── videos.py
│   │   │       ├── camera.py
│   │   │       ├── categories.py
│   │   │       └── settings.py
│   │   ├── services/
│   │   │   ├── face_engine.py        # interface + InsightFaceEngine
│   │   │   ├── gallery_index.py
│   │   │   ├── analysis_service.py
│   │   │   ├── video_service.py      # decode + 3 fps default sampling + aggregation (Phase 11)
│   │   │   ├── camera_service.py     # RTSP read, MJPEG JPEG, ONVIF PTZ, reconnect (Phase 12)
│   │   │   ├── camera_session_service.py  # session thread, recognition cadence, DB upsert
│   │   │   ├── camera_config_service.py   # camera_ip/user/password in settings (Phase 14)
│   │   │   ├── person_service.py
│   │   │   ├── category_service.py
│   │   │   ├── storage_service.py
│   │   │   └── settings_service.py
│   │   └── utils/
│   │       └── image_utils.py        # decode, EXIF rotate, RGB convert, resize, crop, thumbnail
│   ├── tests/
│   │   ├── unit/                     # gallery_index, image_utils, matching rules
│   │   ├── api/                      # endpoint tests with fake FaceEngine
│   │   └── fixtures/                 # small sample images
│   ├── scripts/
│   │   ├── evaluate.py               # accuracy metrics on eval/ dataset
│   │   └── cleanup_orphans.py
│   └── storage/                      # runtime data, git-ignored (paths relative to backend/)
│       ├── visage.db
│       ├── uploads/                  # analysis images
│       ├── videos/                   # uploaded videos (Phase 11)
│       ├── thumbs/                   # analysis + reference + video thumbnails
│       └── references/               # reference photos / face crops, by person id
├── frontend/
│   ├── package.json
│   ├── vite.config.ts                # dev proxy /api and /media → :8000
│   ├── index.html
│   └── src/
│       ├── main.ts
│       ├── App.vue
│       ├── router/index.ts
│       ├── api/                      # http client, persons, analyses, videos, camera, settings
│       ├── stores/                   # persons, analyses, videos, settings
│       ├── views/                    # Home, About, AnalyzeList/New, AnalysisDetail, VideoList/New/Detail, CameraList/New/Detail, Persons, PersonDetail, Settings
│       ├── components/               # ImageUploader, FaceOverlay, FaceList, AssignFaceDialog, CameraConfigForm, CategoryManager, CategoryScopeSelect, ...
│       ├── composables/              # useImageScale, useToast
│       ├── types/                    # API types
│       └── assets/
└── eval/
    ├── README.md                     # how the test set was built, sources, licenses
    ├── data/                         # test images (not committed if licensed)
    └── results/                      # metrics, threshold curves
```

---

## 4. ປາຍທາງ API

ເສັ້ນທາງພື້ນຖານ `/api/v1`. ໃຊ້ JSON ເວັ້ນແຕ່ຈະລະບຸ. ໄຟລ໌ຮູບຖືກເສີບຈາກ `/media/...`.

### 4.1 ຂໍ້ກຳນົດທົ່ວໄປ
- **ການແບ່ງໜ້າ:** `page` (ຄ່າເລີ່ມຕົ້ນ 1), `page_size` (ຄ່າເລີ່ມຕົ້ນ 20, ສູງສຸດ 100). ການຕອບສະໜອງ: `items`, `total`, `page`, `page_size`.
- **ລະຫັດຂໍ້ຜິດພາດ (HTTP → code):** 400 `BAD_REQUEST`; 404 `NOT_FOUND`; 409 `DUPLICATE_NAME`, `SESSION_ACTIVE`; 413 `FILE_TOO_LARGE`; 415 `UNSUPPORTED_MEDIA`; 422 `VALIDATION_ERROR`, `NO_FACE`, `MULTIPLE_FACES`, `IMAGE_TOO_LARGE_PIXELS`, `VIDEO_TOO_LONG`; 503 `MODEL_NOT_READY`, `CAMERA_UNAVAILABLE`; 500 `INTERNAL_ERROR`.

### 4.2 ຕາຕະລາງປາຍທາງ

| # | ວິທີ ແລະ ເສັ້ນທາງ | ຈຸດປະສົງ | ຄຳຮ້ອງຂໍ | ການຕອບສະໜອງ | FRs |
|---|---|---|---|---|---|
| 1 | `GET /health` | ສະຖານະບໍລິການ ແລະ ໂມເດລ. | – | `status`, `model_ready`, `model_name` | E-16 |
| 2 | `POST /analyses` | ອັບໂຫຼດ ແລະ ວິເຄາະຮູບ. | multipart `image`, `category?` (key ໝວດ; ວ່າງ = ທັງໝົດ) | 201 ການວິເຄາະ (ພ້ອມໜ້າ) | 001–007, 015, 037 |
| 3 | `GET /analyses` | ລາຍການປະຫວັດ, ໃໝ່ສຸດກ່ອນ. | `page`, `page_size`, `query?` (ຊື່ໄຟລ້ອມ) | ລາຍການການວິເຄາະສະຫຼຸບແບ່ງໜ້າ | 015, 046 |
| 4 | `GET /analyses/{id}` | ໜຶ່ງການວິເຄາະພ້ອມໜ້າ. | – | ການວິເຄາະ (ພ້ອມໜ້າ) | 016 |
| 5 | `DELETE /analyses/{id}` | ລຶບການວິເຄາະ ແລະ ໄຟລ໌. | – | 204 | 017 |
| 6 | `PUT /analyses/{id}/faces/{face_id}/label` | ກຳນົດ, ແກ້ໄຂ ຫຼື ໝາຍໜ້າເປັນ ບໍ່ຮູ້ຈັກ. | `person_id` (nullable) **ຫຼື** `new_person {name, category}`; `add_as_reference` (bool) | ໜ້າທີ່ອັບເດດແລ້ວ | 013, 014 |
| 7 | `GET /persons` | ລາຍຊື່ບຸກຄົນ. | `query`, `category`, `page`, `page_size` | ລາຍການບຸກຄົນສະຫຼຸບແບ່ງໜ້າ | 010 |
| 8 | `POST /persons` | ສ້າງບຸກຄົນ. | `name`, `category`, `notes?` | 201 ບຸກຄົນ | 008 |
| 9 | `GET /persons/{id}` | ບຸກຄົນພ້ອມຮູບອ້າງອິງ. | – | ລາຍລະອຽດບຸກຄົນ | 010 |
| 10 | `PATCH /persons/{id}` | ແກ້ໄຂຊື່/ໝວດ/ໝາຍເຫດ. | ຟິລດ໌ບາງສ່ວນ | ບຸກຄົນ | 011 |
| 11 | `DELETE /persons/{id}` | ລຶບບຸກຄົນ + ຮູບອ້າງອິງ. | – | 204 | 012 |
| 12 | `POST /persons/{id}/references` | ເພີ່ມຮູບອ້າງອິງ (ເປັນຊຸດ, ສູງສຸດ 10 ໄຟລ໌). | multipart `files[]` | 200 ພ້ອມຜົນຕໍ່ໄຟລ໌: `accepted[]`, `rejected[] {filename, code, message}` | 009 |
| 13 | `DELETE /persons/{id}/references/{ref_id}` | ລຶບຮູບອ້າງອິງໜຶ່ງຮູບ. | – | 204 | 012 |
| 14 | `GET /settings` | ອ່ານການຕັ້ງຄ່າ. | – | `match_threshold`, `max_upload_mb`, `max_faces` | 018 |
| 15 | `PUT /settings` | ອັບເດດຂີດຈຳກັດ. | `match_threshold` (0–1) | ການຕັ້ງຄ່າ | 018 |
| 16 | `POST /video-analyses` | ອັບໂຫຼດ ແລະ ວິເຄາະວິດີໂອ (≤ 30 s). | multipart `video`, `category?` (ວ່າງ = ທັງໝົດ) | 201 ການວິເຄາະວິດີໂອ (ພ້ອມບຸກຄົນ, `width`/`height`, `frames[]`) | 019–021, 037, 041 |
| 17 | `GET /video-analyses` | ລາຍການການວິເຄາະວິດີໂອ, ໃໝ່ສຸດກ່ອນ. | `page`, `page_size`, `query?` (ຊື່ໄຟລ້ອມ) | ລາຍການສະຫຼຸບແບ່ງໜ້າ | 021, 046 |
| 18 | `GET /video-analyses/{id}` | ໜຶ່ງການວິເຄາະວິດີໂອພ້ອມບຸກຄົນ ແລະ ກອບອ້ອມຕໍ່ frame. | – | ລາຍລະອຽດ (ພ້ອມ `width`/`height`, `frames[]`) | 021, 041 |
| 19 | `DELETE /video-analyses/{id}` | ລຶບການວິເຄາະວິດີໂອ ແລະ ໄຟລ໌. | – | 204 | 021 |
| 20 | `POST /camera/sessions` | ເລີ່ມ session ກ້ອງ (ພຽງໜຶ່ງ session). | `name?` (≤ 100 ຕົວອັກສອນ), `category?` (ວ່າງ = ທັງໝົດ), `source?` (`reolink` ຄ່າເລີ້ມຕົ້ນ \| `webcam` \| `browser`) | 201 ສະຖານະ session (ພ້ອມ `source`) | 022, 026, 038–040, 047 |
| 21 | `POST /camera/sessions/{id}/stop` | ຢຸດ session, ຢຸດ PTZ (Reolink) ແລະ ປ່ອຍກ້ອງ/webcam. | – | ສະຖານະ session | 022 |
| 22 | `GET /camera/sessions/{id}` | ສະຖານະ session + ລາຍຊື່ບຸກຄົນທີ່ຖືກຮັບຮູ້. | – | session ພ້ອມ `people[]` | 023, 024 |
| 23 | `GET /camera/status` | session ທີ່ active ຫຼື null (ສຳລັບໂຫຼດໜ້າຄືນ). | – | session ຫຼື `null` | 022 |
| 24 | `GET /camera/stream` | MJPEG ສົດຈາກກ້ອງ (`multipart/x-mixed-replace`); ກອບອ້ອມ/ປ້າຍຖືກແຕ້ມໃສ່ JPEG (AD-29); ສະເພາະ `reolink`/`webcam` (browser → 404). | – | ກະແສ JPEG | 022, 042 |
| 25 | `POST /camera/ptz` | ເຄື່ອນ/ຢຸດ pan/tilt ຜ່ານ ONVIF (Reolink ເທົ່ານັ້ນ; session webcam/browser → 400). | `direction` (left/right/up/down), `action` (start/stop), `speed` 0–1 | 204 | 025, 040 |
| 26 | `GET /camera/sessions` | ປະຫວັດ session ໃໝ່ສຸດກ່ອນ. | `page`, `page_size`, `query?` (ຊື່ session) | ລາຍການສະຫຼຸບແບ່ງໜ້າ | 027, 046 |
| 27 | `POST /camera/sessions/{id}/continue` | ເປີດ session ເດີມຄືນ (id/ຊື່ເດີມ). | – | ສະຖານະ session | 028 |
| 28 | `GET /camera/sessions/{id}/export.csv` | ດາວໂຫຼດລາຍລະອຽດ session ເປັນ CSV. | – | `text/csv` (UTF-8 + BOM) | 029 |
| 29 | `GET /camera/config` | ອ່ານການຕັ້ງຄ່າກ້ອງ (ບໍ່ມີ password). | – | `ip`, `user`, `password_set` | 030 |
| 30 | `PUT /camera/config` | ບັນທຶກການຕັ້ງຄ່າກ້ອງ (password ຫວ່າງ = ຮັກສາເດີມ). | `ip`, `user`, `password?` | ການຕັ້ງຄ່າ (ບໍ່ມີ password) | 030 |
| 31 | `DELETE /camera/sessions/{id}` | ລຶບ session ທີ່ຢຸດແລ້ວ ແລະ ແຖວຜູ້ທີ່ພົບ. | – | 204 | 032 |
| 32 | `GET /categories` | ລາຍການໝວດ + ຈຳນວນຄົນ. | – | `items[]` (`id`, `key`, `name`, `person_count`) | 035 |
| 33 | `POST /categories` | ເພີ່ມໝວດ. | `name` | 201 ໝວດ | 035 |
| 34 | `PATCH /categories/{id}` | ປ່ຽນຊື່ສະແດງ. | `name` | ໝວດ | 035 |
| 35 | `DELETE /categories/{id}` | ລຶບໝວດທີ່ບໍ່ມີຄົນໃຊ້. | – | 204 (409 ຖ້າໃຊ້ຢູ່) | 035 |
| 36 | `POST /camera/sessions/{id}/frame` | ສົ່ງ frame ຈາກກ້ອງບຣາວເຊີ ແລະ ຮັບກອບ overlay (session `browser` ທີ່ active ເທົ່ານັ້ນ; ອື່ນ → 400). | multipart `frame` (JPEG/PNG, ຂີດຈຳກັດອັບໂຫຼດ) | `{width, height, boxes[]{x,y,w,h,label,known}}` | 048 |
| – | `GET /media/{path}` | ໄຟລ໌ຮູບສະຖິຕິ (ບໍ່ຢູ່ພາຍໃຕ້ `/api`). | – | ໄບຕ໌ຂອງຮູບ | 004, 010 |

### 4.3 ຮູບຮ່າງການຕອບສະໜອງຫຼັກ (ລາຍການຟິລດ໌)

**ການວິເຄາະ (Analysis)**
`id`, `image_url`, `thumb_url`, `original_filename`, `width`, `height`, `face_count`, `faces_skipped`, `model_name`, `threshold_used`, `category_used` (key ຫຼື `null` = ທັງໝົດ), `inference_ms`, `created_at`, `faces[]`

**ໜ້າ (Face)**
`id`, `bbox {x, y, w, h}` (ພິກເຊວຂອງຮູບຕົ້ນສະບັບ), `det_score`, `person {id, name, category}` ຫຼື `null`, `similarity` ຫຼື `null`, `label_status` (`auto_matched`, `auto_unknown`, `manual_assigned`, `manual_unknown`)

**ບຸກຄົນ (ສະຫຼຸບ)**
`id`, `name`, `category`, `reference_count`, `thumb_url`, `created_at`

**ບຸກຄົນ (ລາຍລະອຽດ)**
ຟິລດ໌ສະຫຼຸບ + `notes`, `references[] {id, image_url, thumb_url, created_at}`

**ການວິເຄາະວິດີໂອ (VideoAnalysis, Phase 11/24)**
`id`, `video_url`, `thumb_url`, `original_filename`, `duration_ms`, `width`, `height` (ພິກເຊວວິດີໂອຕົ້ນສະບັບ; `null` ສຳລັບແຖວເກົ່າ), `sampled_fps`, `frames_analyzed`, `model_name`, `threshold_used`, `category_used` (key ຫຼື `null`), `inference_ms`, `created_at`, `people[]`, `frames[]`

**ບຸກຄົນໃນວິດີໂອ (VideoPerson)**
`person {id, name, category}` ຫຼື `null` (Unknown), `frames_seen`, `best_similarity`, `first_seen_ms`, `last_seen_ms`, `crop_url`

**Frame ວິດີໂອ (VideoFrame, Phase 24)**
`time_ms`, `boxes[]`

**ກອບໃນ frame ວິດີໂອ (VideoBox, Phase 24)**
`x`, `y`, `w`, `h` (ພິກເຊວຂອງວິດີໂອຕົ້ນສະບັບ), `person_id` ຫຼື `null` (Unknown), `similarity` ຫຼື `null`

**Session ກ້ອງ (CameraSession, Phase 12/13/29)**
`id`, `name`, `source` (`reolink`, `webcam` ຫຼື `browser`), `category_used` (key ຫຼື `null`), `status` (`active`, `stopped`), `started_at`, `ended_at`, `connected`, `people[]`, `unknown_current`, `unknown_sightings`

**Frame ກ້ອງບຣາວເຊີ (CameraFrameOut, Phase 29)**
`width`, `height` (ພິກເຊວຂອງ frame ທີ່ສົ່ງມາ), `boxes[] {x, y, w, h, label, known}`

**Session ສະຫຼຸບ (CameraSessionSummary, Phase 13)**
`id`, `name`, `source`, `category_used`, `status`, `started_at`, `ended_at`, `people_count`

**ການຕັ້ງຄ່າກ້ອງ (CameraConfig, Phase 14)**
`ip`, `user`, `password_set` (boolean) — password ບໍ່ເຄີຍຖືກສົ່ງກັບ

**ໝວດ (Category, Phase 21)**
`id`, `key` (ຄົງທີ່, ເຊັ່ນ `artist` ຫຼື `cat_ab12cd34`), `name` (ສະແດງ, ແກ້ໄດ້), `person_count`

**ບຸກຄົນໃນ session (SessionPerson)**
`person_id` ຫຼື `null`, `name` (snapshot), `first_seen`, `last_seen`, `sightings`, `best_similarity`, `crop_url`, `frame_url`

### 4.4 ໝາຍເຫດການເຮັດວຽກ
- `POST /analyses` ເປັນແບບ atomic: ຫຼື ການວິເຄາະ, ໜ້າ ແລະ ໄຟລ໌ມີຢູ່ທັງໝົດ, ຫຼື ບໍ່ມີເລີຍ (NFR-010).
- ຖ້າການກວດພົບໜ້າຫຼາຍກວ່າ `max_faces`, ຈະເກັບພຽງ `max_faces` ອັນທຳອິດ; `faces_skipped` ບັນທຶກຈຳນວນທີ່ເຫຼືອ ແລະ UI ຈະສະແດງການແຈ້ງ (E-02).
- `PUT .../label` ທີ່ມີ `person_id = null` ແລະ ບໍ່ມີ `new_person` ໝາຍເຖິງ "Mark as Unknown" ແລະ ຈະບໍ່ສົນໃຈ `add_as_reference` (Q-05). ຖ້າມີບຸກຄົນ ແລະ `add_as_reference = true`, ຮູບຕັດໜ້າ ແລະ ເອັມເບດດິງທີ່ເກັບໄວ້ຈະກາຍເປັນຮູບອ້າງອິງໃໝ່, ແລະ ດັດຊະນີຄັງຮູບຈະຖືກໂຫຼດໃໝ່.
- ການປ່ຽນຂີດຈຳກັດມີຜົນຕໍ່ການວິເຄາະໃນອະນາຄົດເທົ່ານັ້ນ (E-12).
- ການລຶບບຸກຄົນຈະຕັ້ງ `faces.person_id` ເປັນ null; UI ສະແດງ "ບໍ່ຮູ້ຈັກ" (E-11).
- `POST /video-analyses` ເປັນ atomic ຄືກັນ; ບໍ່ມີແຖວຕໍ່ frame — ພຽງແຕ່ຜົນລວມຕໍ່ບຸກຄົນ (AD-14).
- ວິດີໂອຖືກສຸ່ມ 3 fps (ຄ່າເລີ້ມຕົ້ນ) ແລະ ສຽງຖືກລະເວັ້ນ; ໄຟລ໌ເດີມຖືກເກັບໄວ້ຫຼິ້ນ (E-21).
- ການລຶບບຸກຄົນຈະຕັ້ງ `video_people.person_id` ເປັນ null; UI ສະແດງ "ບໍ່ຮູ້ຈັກ" (E-22).
- ມີ session ກ້ອງໄດ້ພຽງໜຶ່ງ; ຄຳຮ້ອງທີ່ສອງໄດ້ 409 `SESSION_ACTIVE` (E-25). ການເລີ່ມ session ລົ້ມເຫຼວ (RTSP ບໍ່ຕອບ) ສົ່ງ 503 `CAMERA_UNAVAILABLE` ແລະ ບໍ່ສ້າງແຖວ (E-23).
- ໃນ session, ການຮັບຮູ້ແລ່ນທຸກໆ `VISAGE_CAMERA_DETECT_INTERVAL_SECONDS` (ຄ່າເລີ້ມຕົ້ນ 0.4 s) ເທິງ frame ຫຼ້າສຸດ; ແຕ່ລະຄົນຖືກບັນທຶກເປັນໜຶ່ງແຖວ **ຄັ້ງທຳອິດທີ່ເຫັນ** ເທົ່ານັ້ນ (`first_seen = last_seen`, `sightings = 1`); ຮອບຕໍ່ໄປສະແດງ overlay ດ້ວຍຄ່າ cache ແລະ ບໍ່ອັບເດດ DB/ໄຟລ໌ (AD-18, AD-30).
- Unknown ບໍ່ຖືກບັນທຶກ ແລະ ບໍ່ມີຮູບໃບໜ້າຖືກເກັບ; ຕົວນັບ Unknown ສະແດງສົດຈາກຫນ່ວຍຄວາມຈຳເທົ່ານັ້ນ.
- ການຢຸດ session ສົ່ງ ONVIF `Stop` ກ່ອນ, ຢຸດ thread, ປ່ອຍ `VideoCapture` ແລະ ບັນທຶກ `ended_at`; ຖ້າ server ລີສະຕາດ, session ທີ່ active ຖືກປິດຕອນເລີ່ມ (E-28).
- ຊື່ session: ຫວ່າງ → `Session #<id>`; ຍາວ > 100 → 422 (E-31). ຊື່ຖືກສະແດງໃນໜ້າ, ປະຫວັດ ແລະ CSV.
- ການສືບຕໍ່ (AD-19): ຖ້າມີ session active ອື່ນ → 409 (E-29); session ບໍ່ມີ → 404 (E-30); ຖ້າສຳເລັດ, `status='active'`, `ended_at=NULL`, ແຖວບຸກຄົນເດີມຄົງຢູ່.
- CSV (AD-20): ຫົວຕາຕະລາງ `session_name, started_at, ended_at, person, first_seen, last_seen, sightings, best_similarity`; ໜຶ່ງແຖວຕໍ່ຄົນທີ່ຖືກຮັບຮູ້; ບໍ່ມີ Unknown; ໃຊ້ຊື່ snapshot ແລະ ສົ່ງອອກໄດ້ເຖິງແມ່ນ session ຍັງ active (E-32, E-33).
- ການຕັ້ງຄ່າກ້ອງ (AD-21): `GET/PUT /camera/config`; ແກ້ໄດ້ສະເພາະເມື່ອບໍ່ມີ session active (E-34); IP/user ຫວ່າງ → 422, password ຫວ່າງ = ຮັກສາເດີມ (E-35); manager ອ່ານຄ່າຈາກ DB ຕອນ start/continue; ຖ້າຍັງບໍ່ຕັ້ງຄ່າ → 503 (E-36). Password ບໍ່ຖືກສົ່ງກັບ ຫຼື log (NFR-015).
- ຄີບອດ PTZ (AD-22): ລູກສອນ ← ↑ → ↓ ເທິງ `window` ຂະນະ session active; ບໍ່ຮັບເມື່ອ focus ຢູ່ input/textarea; `keyup` ຫຼື `blur` ສົ່ງ `Stop`.
- MJPEG URL ມີ nonce (`&v=<n>`) ແລະ `<img :key="streamUrl">` ເພື່ອບັງຄັບ request ໃໝ່ຫຼັງ stop/continue (session id ອາດຄືເກົ່າ, T-097).
- ໝວດ (AD-25): `persons.category` ເກັບ `key`; ການສ້າງ/ແກ້ໄຂບຸກຄົນກວດ key ກັບ `categories` (422 ຖ້າບໍ່ມີ); ປ່ຽນຊື່ສະແດງພຽງ `categories.name`; ລຶບໄດ້ສະເພາະ `person_count = 0` (409 `CATEGORY_IN_USE`); ຊື່ຊ້ຳ → 409 `DUPLICATE_CATEGORY`.
- ຂອບເຂດໝວດ (AD-26): `category?` ຖືກກວດກັບ `categories` (422 ຖ້າບໍ່ມີ, E-47); ວ່າງ = ທັງໝົດ; ມີຄ່າ = ຈັບຄູ່ສະເພາະບຸກຄົນ key ນັ້ນ, ຄົນອື່ນເປັນ Unknown (E-48); scope ຖືກບັນທຶກໃນ `category_used` ແລະ ບໍ່ປ່ຽນແປງຜົນເກົ່າ (E-49); session ທີ່ສືບຕໍ່ໃຊ້ scope ເດີມ.
- ການລຶບ session: ອະນຸຍາດສະເພາະ session ທີ່ຢຸດແລ້ວ (409 ຖ້າ active, 404 ຖ້າບໍ່ມີ); ແຖວ `session_people` ແລະ ຮູບຕັດ `sessions/{session_id}/` ຖືກລຶບ (E-39, E-40).
- ການຄົ້ນຫາປະຫວັດ (AD-33): `query?` ໃນ #3/#17/#26, trim ແລະ ຈຳກັດ ≤ 100; ວ່າງ = ບໍ່ກັ່ນຕອງ (E-66); ກັ່ນຕອງ `original_filename` ຫຼື `camera_sessions.name` ດ້ວຍ `LIKE` case-insensitive ແລະ escape `%`/`_` (E-67); `total` ນັບສະເພາະທີ່ກົງ (E-68); ຜົນວ່າງສົ່ງ `items: []`. ໜ້າ UI reset ໜ້າ 1 ເມື່ອຄົ້ນຫາ (E-69).
- ຮູບຕັດ ແລະ frame (AD-23/AD-24, ປ່ຽນແປງໂດຍ AD-30): ໜຶ່ງໄຟລ໌ແຕ່ລະຊະນິດຕໍ່ຄົນຕໍ່ session ຈາກການຈັບຄູ່ **ຄັ້ງທຳອິດ**; ບໍ່ມີການແທນເມື່ອຄະແນນດີຂຶ້ນ; ຖ້າ commit ລົ້ມເຫຼວ ລຶບໄຟລ໌ໃໝ່ (E-41). Unknown ບໍ່ມີໄຟລ໌; ລຶບບຸກຄົນບໍ່ລຶບຮູບໃນ session.
- ກ້ອງບຣາວເຊີ (AD-34): `source = browser` ບໍ່ເປີດ stream/thread; frame ທີ່ສົ່ງຜ່ານ #36 ຖືກປະມວນຜົນແບບ synchronous ດ້ວຍ `_recognize` ດຽວກັນ (first-sighting, cache, scope, ຮູບຕັດ/frame); ຕອບ `boxes` ໃນພິກເຊວຂອງ frame; session ອື່ນ ຫຼື ຢຸດແລ້ວ → 400 (E-72); ບໍ່ມີໃບໜ້າ → `boxes: []` (E-74); ການສືບຕໍ່ບໍ່ເປີດກ້ອງຝັ່ງ server; ບໍ່ມີ PTZ (400) ແລະ ບໍ່ມີ MJPEG (404); ຕ້ອງ secure context ຫຼື flag (A-21, E-70/E-71).
- ກ້ອງຄອມພິວເຕີ (AD-27): `source` ໃນ `POST /camera/sessions` (ຄ່າເລີ້ມຕົ້ນ `reolink`; ຄ່າອື່ນ → 422, E-54); `webcam` ເປີດດ້ວຍ OpenCV index ຈາກ `VISAGE_WEBCAM_INDEX` (ຄ່າເລີ້ມຕົ້ນ 0), ບໍ່ອ່ານ `camera_*` settings; ເປີດບໍ່ໄດ້ → 503 `CAMERA_UNAVAILABLE` (E-50); `POST /camera/ptz` ຂະນະ session webcam → 400 `BAD_REQUEST` (E-51); ການສືບຕໍ່ໃຊ້ `source` ເດີມ (E-52); ປ່ອຍ webcam ຕອນຢຸດ/shutdown (NFR-016).
- ກອບອ້ອມວິດີໂອ (AD-28): ແຕ່ລະ frame ທີ່ສຸ່ມມີແຖວ `video_frames` ແມ້ກະທັ້ງບໍ່ມີກອບ (`boxes: []`, E-58); ກອບຖືກປັບເປັນພິກເຊວວິດີໂອຕົ້ນສະບັບ (E-59); ຕັດຕາມ `max_faces` (E-55); ບຸກຄົນຖືກລຶບ → `person_id = NULL` (E-57); ແຖວເກົ່າ → `frames: []` (E-56); overlay ໃຊ້ frame ທີ່ສຸ່ມຫຼ້າສຸດທີ່ `time_ms ≤ currentTime` (E-60).
- ກອບອ້ອມກ້ອງ (AD-29): overlay ຖືກແຕ້ມໃສ່ JPEG MJPEG ເທົ່ານັ້ນ; ປ້າຍ `ຊື່ · XX%` (ຂຽວ) / `ບໍ່ຮູ້ຈັກ` (ແດງ); ລ້າງເມື່ອຂາດສະຕຣີມ ຫຼື ຂະໜາດ frame ບໍ່ກົງ (E-61); ບໍ່ພົບຟອນລາວ → OpenCV `putText` (E-62).

---

## 5. ແບບຈຳລອງຂໍ້ມູນ

### 5.1 ແຜນພາບ ER

```mermaid
erDiagram
    PERSONS ||--o{ REFERENCE_IMAGES : has
    PERSONS ||--o{ FACES : "labeled as (nullable)"
    ANALYSES ||--o{ FACES : contains
    PERSONS ||--o{ VIDEO_PEOPLE : "labeled as (nullable)"
    VIDEO_ANALYSES ||--o{ VIDEO_PEOPLE : contains
    VIDEO_ANALYSES ||--o{ VIDEO_FRAMES : contains
    VIDEO_FRAMES ||--o{ VIDEO_BOXES : contains
    PERSONS ||--o{ VIDEO_BOXES : "labeled as (nullable)"
    PERSONS ||--o{ SESSION_PEOPLE : "labeled as (nullable)"
    CAMERA_SESSIONS ||--o{ SESSION_PEOPLE : contains
    SETTINGS {
        text key PK
        text value
    }
    CATEGORIES {
        int id PK
        text key UK
        text name UK
        datetime created_at
    }
    PERSONS {
        int id PK
        text name UK
        text category
        text notes
        datetime created_at
        datetime updated_at
    }
    REFERENCE_IMAGES {
        int id PK
        int person_id FK
        text file_path
        text thumb_path
        blob embedding
        real det_score
        text model_name
        datetime created_at
    }
    ANALYSES {
        int id PK
        text image_path
        text thumb_path
        text original_filename
        int width
        int height
        int face_count
        int faces_skipped
        text model_name
        real threshold_used
        int inference_ms
        datetime created_at
    }
    FACES {
        int id PK
        int analysis_id FK
        int idx
        int bbox_x
        int bbox_y
        int bbox_w
        int bbox_h
        real det_score
        blob embedding
        int person_id FK
        real similarity
        text label_status
        datetime created_at
    }
    VIDEO_ANALYSES {
        int id PK
        text video_path
        text thumb_path
        text original_filename
        int duration_ms
        int width
        int height
        int sampled_fps
        int frames_analyzed
        text model_name
        real threshold_used
        int inference_ms
        datetime created_at
    }
    VIDEO_FRAMES {
        int id PK
        int video_analysis_id FK
        int time_ms
    }
    VIDEO_BOXES {
        int id PK
        int frame_id FK
        int person_id FK
        int bbox_x
        int bbox_y
        int bbox_w
        int bbox_h
        real similarity
    }
    VIDEO_PEOPLE {
        int id PK
        int video_analysis_id FK
        int person_id FK
        int frames_seen
        real best_similarity
        int first_seen_ms
        int last_seen_ms
        text crop_path
        datetime created_at
    }
    CAMERA_SESSIONS {
        int id PK
        text name
        text source
        datetime started_at
        datetime ended_at
        text status
    }
    SESSION_PEOPLE {
        int id PK
        int session_id FK
        int person_id FK
        text name
        datetime first_seen
        datetime last_seen
        int sightings
        real best_similarity
        text crop_path
        text frame_path
    }
```

### 5.2 ລາຍລະອຽດຕາຕະລາງ

**`categories` (Phase 21)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| key | TEXT | NOT NULL, UNIQUE, ບໍ່ສົນຕົວພິມໃຫຍ່-ນ້ອຍ (`COLLATE NOCASE`) |
| name | TEXT | NOT NULL, UNIQUE, ບໍ່ສົນຕົວພິມໃຫຍ່-ນ້ອຍ (`COLLATE NOCASE`) |
| created_at | DATETIME | NOT NULL |

**`persons`**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NOT NULL, UNIQUE, ບໍ່ສົນຕົວພິມໃຫຍ່-ນ້ອຍ (`COLLATE NOCASE`) |
| category | TEXT | NOT NULL — `key` ຂອງໝວດ (service ກວດ; ບໍ່ມີ CHECK ຫຼັງ migration) |
| notes | TEXT | NULL |
| created_at, updated_at | DATETIME | NOT NULL |

**`reference_images`**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| person_id | INTEGER | NOT NULL, FK → persons.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| file_path | TEXT | NOT NULL (ອ້າງອີງຈາກ `storage/`) |
| thumb_path | TEXT | NOT NULL |
| embedding | BLOB | NOT NULL — 512 × float32, ປັບມາດຕະຖານ L2 (2,048 ໄບຕ໌) |
| det_score | REAL | NOT NULL |
| model_name | TEXT | NOT NULL |
| created_at | DATETIME | NOT NULL |

**`analyses`**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| image_path, thumb_path | TEXT | NOT NULL |
| original_filename | TEXT | NOT NULL (ສຳລັບສະແດງເທົ່ານັ້ນ; ບໍ່ເຄີຍໃຊ້ເປັນເສັ້ນທາງ) |
| width, height | INTEGER | NOT NULL |
| face_count | INTEGER | NOT NULL, ≥ 0 |
| faces_skipped | INTEGER | NOT NULL, ຄ່າເລີ່ມຕົ້ນ 0, ≥ 0 (ໜ້າທີ່ຖືກຕັດອອກໂດຍຂີດຈຳກັດ, E-02) |
| model_name | TEXT | NOT NULL |
| threshold_used | REAL | NOT NULL, 0–1 |
| category_used | TEXT | NULL — key ໝວດທີ່ໃຊ້; NULL = ທັງໝົດ (AD-26) |
| inference_ms | INTEGER | NOT NULL |
| created_at | DATETIME | NOT NULL, ມີດັດຊະນີ (ລາຍການຈາກຫຼາຍໄປໜ້ອຍ) |

**`faces`**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| analysis_id | INTEGER | NOT NULL, FK → analyses.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| idx | INTEGER | NOT NULL — ລຳດັບພາຍໃນຮູບ |
| bbox_x, bbox_y, bbox_w, bbox_h | INTEGER | NOT NULL — ພິກເຊວຂອງຮູບຕົ້ນສະບັບ |
| det_score | REAL | NOT NULL |
| embedding | BLOB | NOT NULL — ເກັບໄວ້ເພື່ອໃຫ້ "ກຳນົດເປັນຮູບອ້າງອິງ" ບໍ່ຕ້ອງ inference ຄືນ |
| person_id | INTEGER | NULL, FK → persons.id, **ON DELETE SET NULL**, ມີດັດຊະນີ |
| similarity | REAL | NULL — ຄະແນນດີທີ່ສຸດທີ່ພົບ, ເຖິງແມ່ນຕ່ຳກວ່າຂີດຈຳກັດ |
| label_status | TEXT | NOT NULL, CHECK ໃນ (`auto_matched`, `auto_unknown`, `manual_assigned`, `manual_unknown`) |
| created_at | DATETIME | NOT NULL |

**`video_analyses` (Phase 11)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| video_path, thumb_path | TEXT | NOT NULL (ອ້າງອີງຈາກ `storage/`) |
| original_filename | TEXT | NOT NULL (ສະແດງເທົ່ານັ້ນ) |
| duration_ms | INTEGER | NOT NULL, ≥ 0, ເຖິງ 30,000 |
| width, height | INTEGER | NULL — ພິກເຊວວິດີໂອຕົ້ນສະບັບ (Phase 24); NULL ສຳລັບແຖວເກົ່າ |
| sampled_fps | INTEGER | NOT NULL, ຄ່າເລີ່ມຕົ້ນ 1 |
| frames_analyzed | INTEGER | NOT NULL, ≥ 0 |
| model_name | TEXT | NOT NULL |
| threshold_used | REAL | NOT NULL, 0–1 |
| category_used | TEXT | NULL — key ໝວດທີ່ໃຊ້; NULL = ທັງໝົດ (AD-26) |
| inference_ms | INTEGER | NOT NULL |
| created_at | DATETIME | NOT NULL, ມີດັດຊະນີ |

**`video_people` (Phase 11)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| video_analysis_id | INTEGER | NOT NULL, FK → video_analyses.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| person_id | INTEGER | NULL, FK → persons.id, **ON DELETE SET NULL**, ມີດັດຊະນີ |
| frames_seen | INTEGER | NOT NULL, ≥ 0 |
| best_similarity | REAL | NULL — ຄະແນນສູງສຸດທີ່ພົບ |
| first_seen_ms, last_seen_ms | INTEGER | NOT NULL, ≥ 0 |
| crop_path | TEXT | NOT NULL — ຮູບຕັດທີ່ດີທີ່ສຸດ |
| created_at | DATETIME | NOT NULL |

**`video_frames` (Phase 24)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| video_analysis_id | INTEGER | NOT NULL, FK → video_analyses.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| time_ms | INTEGER | NOT NULL, ≥ 0 — ເວລາຂອງ frame ທີ່ສຸ່ມ |
| — | — | UNIQUE (`video_analysis_id`, `time_ms`) |

**`video_boxes` (Phase 24)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| frame_id | INTEGER | NOT NULL, FK → video_frames.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| person_id | INTEGER | NULL, FK → persons.id, **ON DELETE SET NULL**, ມີດັດຊະນີ — NULL = ບໍ່ຮູ້ຈັກ |
| bbox_x, bbox_y, bbox_w, bbox_h | INTEGER | NOT NULL — ພິກເຊວຂອງວິດີໂອຕົ້ນສະບັບ |
| similarity | REAL | NULL — ຄະແນນທີ່ໃຊ້ (Unknown ອາດມີຄະແນນຕ່ຳກວ່າຂີດຈຳກັດ) |

**`camera_sessions` (Phase 12)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NULL — ຊື່ session; NULL → ສະແດງ `Session #<id>` |
| source | TEXT | NOT NULL, DEFAULT `'reolink'`, CHECK ໃນ (`reolink`, `webcam`, `browser`) — ແຫຼ່ງກ້ອງ (AD-27, Phase 23; `browser` Phase 29) |
| category_used | TEXT | NULL — key ໝວດຂອງ scope; NULL = ທັງໝົດ (AD-26) |
| started_at | DATETIME | NOT NULL, ມີດັດຊະນີ |
| ended_at | DATETIME | NULL |
| status | TEXT | NOT NULL, CHECK ໃນ (`active`, `stopped`) |

**`session_people` (Phase 12)**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| session_id | INTEGER | NOT NULL, FK → camera_sessions.id, **ON DELETE CASCADE**, ມີດັດຊະນີ |
| person_id | INTEGER | NULL, FK → persons.id, **ON DELETE SET NULL**, ມີດັດຊະນີ |
| name | TEXT | NULL — ຊື່ snapshot ຕອນເຫັນຄັ້ງທຳອິດ |
| first_seen, last_seen | DATETIME | NOT NULL |
| sightings | INTEGER | NOT NULL, ≥ 1 |
| best_similarity | REAL | NULL |
| crop_path | TEXT | NULL — ຮູບຕັດຄະແນນສູງສຸດ (AD-23) |
| frame_path | TEXT | NULL — frame ເຕັມຄະແນນສູງສຸດ (AD-24) |
| — | — | UNIQUE (`session_id`, `person_id`) |

**`settings`**
| ຄີ | ຄ່າເລີ່ມຕົ້ນ | ກົດ |
|---|---|---|
| `match_threshold` | 0.40 (ເລືອກໃນ T-061 ຈາກການກວາດຫາໃນ T-060) | 0.00–1.00 |
| `max_upload_mb` | 10 | ອ່ານໄດ້ຢ່າງດຽວໃນ MVP |
| `max_faces` | 50 | ອ່ານໄດ້ຢ່າງດຽວໃນ MVP |
| `camera_ip` | `VISAGE_CAMERA_IP` | ຕັ້ງໃນ UI; ຄ່າເລີ່ມຕົ້ນຈາກ env |
| `camera_user` | `VISAGE_CAMERA_USER` | ຕັ້ງໃນ UI; ຄ່າເລີ່ມຕົ້ນຈາກ env |
| `camera_password` | `VISAGE_CAMERA_PASSWORD` | ຕັ້ງໃນ UI; **write-only**, ບໍ່ສົ່ງກັບ |

### 5.3 ການຈັດເກັບໄຟລ໌
ອ້າງອີງຈາກໂຟນເດີ `backend/` (ໂຟນເດີທີ່ແລ່ນ; `VISAGE_STORAGE_DIR` ກໍອ້າງອີງຢູ່ນັ້ນ):
```
backend/storage/
  visage.db
  uploads/{uuid}.jpg            # analysis image (re-encoded, EXIF applied)
  videos/{uuid}.{ext}           # uploaded video, original container (Phase 11)
  thumbs/a_{uuid}.jpg           # analysis thumbnail (≈ 320 px)
  thumbs/va_{uuid}.jpg          # video poster thumbnail (Phase 11)
  thumbs/v_{uuid}.jpg           # best crop per recognized person (Phase 11)
  thumbs/r_{uuid}.jpg           # reference thumbnail
  references/{person_id}/{uuid}.jpg
  sessions/{session_id}/{uuid}.jpg  # best face crop per recognized person (Phase 17)
  sessions/{session_id}/f_{uuid}.jpg  # full frame at the best score (Phase 19)
```
ການລຶບແຖວ DB ຈະກະຕຸ້ນການລຶບໄຟລ໌ຂອງມັນ; `cleanup_orphans.py` ຈະຊອກຫາສິ່ງທີ່ຕົກຄ້າງ. Session ກ້ອງ (Phase 12) ບໍ່ຂຽນໄຟລ໌ໃໝ່ — ບໍ່ມີຮູບ ຫຼື crop ຖືກເກັບ.

### 5.4 ກົດລະບຽບຄວາມສົມບູນ
- ບັງຄັບ foreign keys (`PRAGMA foreign_keys=ON`).
- ເອັມເບດດິງຕ້ອງມີມິຕິທີ່ຄາດຫວັງ ແລະ `model_name` ດຽວກັນກັບ engine ທີ່ແລ່ນຢູ່; ດັດຊະນີຄັງຮູບຈະບໍ່ສົນໃຈ ຫຼື ທຳຄືນແຖວຈາກໂມເດລອື່ນ.
- ລຶບບຸກຄົນ → ຮູບອ້າງອິງ cascade; ໜ້າຍັງຄົງແຖວໄວ້ດ້ວຍ `person_id = NULL`.
- ລຶບບຸກຄົນ → `video_people.person_id` ກາຍເປັນ NULL (Phase 11, E-22); ການວິເຄາະວິດີໂອບໍ່ຖືກຄິດໄລ່ຄືນ (E-12).
- ລຶບບຸກຄົນ → `session_people.person_id` ກາຍເປັນ NULL ແຕ່ `name` snapshot ຍັງຄົງ (Phase 12, E-26).
- ມີ session ກ້ອງ active ໄດ້ພຽງໜຶ່ງ; ຕອນ startup, ແຖວ `active` ທີ່ຄ້າງຈາກການລີສະຕາດຖືກປິດ (`ended_at`, `stopped`).
- `settings.camera_password` ບໍ່ຖືກສົ່ງກັບໃນ API response, ບໍ່ຖືກ log ແລະ ບໍ່ຢູ່ໃນ CSV (NFR-015).

---

## 6. ລຳດັບການຈັດຕັ້ງປະຕິບັດ (ສະຫຼຸບ)

ລາຍການກວດສອບລາຍລະອຽດຢູ່ໃນ **`task.md`**. ລຳດັບຖືກເລືອກເພື່ອຫຼຸດຄວາມສ່ຽງດ້ານໂມເດລກ່ອນ, ຈາກນັ້ນສ້າງ backend ຈາກລຸ່ມຂຶ້ນເທິງ, ແລ້ວຈຶ່ງສ້າງ UI.

| ໄລຍະ | ເປົ້າໝາຍ | ເງື່ອນໄຂອອກ |
|---|---|---|
| 0 | Repo, ເຄື່ອງມື, ສະພາບແວດລ້ອມ | backend ແລະ frontend ເລີ່ມໄດ້ ແລະ ຕອບສະໜອງໄດ້. |
| 1 | **spike ເອນຈິນໜ້າ** (ຄວາມສ່ຽງກ່ອນ) | ສະຄຣິບກວດພົບໜ້າ ແລະ ປຽບທຽບສອງຮູບເທິງເຄື່ອງຂອງທ່ານພາຍໃນງົບເວລາ. |
| 2 | ພື້ນຖານ backend: ການຕັ້ງຄ່າ, DB, ໂມເດລ, ຂໍ້ຜິດພາດ, health | `/health` ລາຍງານໂມເດລພ້ອມ; ຕາຕະລາງຖືກສ້າງ. |
| 3 | API ຄັງຮູບ: ບຸກຄົນ + ຮູບອ້າງອິງ | FR-008 … FR-012 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 4 | API ການວິເຄາະ: ອັບໂຫຼດ, ກວດຈັບ, ຈັບຄູ່, ບັນທຶກ | FR-001 … FR-007, FR-015 … FR-017 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 5 | API ການແທັກ, ການແກ້ໄຂ, ການຕັ້ງຄ່າ | FR-013, FR-014, FR-018 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 6 | ພື້ນຖານ frontend: routing, ໄຄເລນ API, ຄັງຂໍ້ມູນ, layout | ໜ້າຕ່າງໆສະແດງຜົນ ແລະ ເອີ້ນ API. |
| 7 | UI: ບຸກຄົນ ແລະ ຮູບອ້າງອິງ | US-005 … US-008 ຜ່ານດ້ວຍມື. |
| 8 | UI: ວິເຄາະ, overlay, ກຳນົດ/ແກ້ໄຂ | US-001 … US-004, US-009, US-010 ຜ່ານດ້ວຍມື. |
| 9 | UI: ປະຫວັດ ແລະ ການຕັ້ງຄ່າ | US-011 … US-013 ຜ່ານດ້ວຍມື. |
| 10 | ການປະເມີນ, ການເຮັດໃຫ້ແຂງແກ່ນ, ເອກະສານ | ລາຍງານຕົວຊີ້ວັດສຳເລັດ; ການກວດ NFR ສຳເລັດ; README ຄົບ. |
| 11 | ການວິເຄາະວິດີໂອ (ຫຼັງ MVP) | ອັບໂຫຼດວິດີໂອ ≤ 30 s ແລ້ວໄດ້ສະຫຼຸບຕໍ່ບຸກຄົນ (T-070..T-074). |
| 12 | session ກ້ອງສົດ (ຫຼັງ MVP) | ເລີ່ມ/ຢຸດ session, ວິດີໂອ MJPEG, pan/tilt ແລະ ບັນທຶກໜຶ່ງແຖວຕໍ່ຄົນຕໍ່ session (T-075..T-079). |
| 13 | ຊື່/ປະຫວັດ/ສືບຕໍ່/CSV (ຫຼັງ MVP) | ຊື່ session, ປະຫວັດ, ສືບຕໍ່ session ເດີມ ແລະ ດາວໂຫຼດ CSV (T-080..T-083). |
| 14 | ຕັ້ງຄ່າກ້ອງ/ຄີບອດ (ຫຼັງ MVP) | ຕັ້ງ IP/user/password ໃນໜ້າ, ທາງລັດຄີລູກສອນ PTZ (T-084..T-087). |
| 15 | ລຶບ session (ຫຼັງ MVP) | ລຶບ session ທີ່ຢຸດແລ້ວພ້ອມແຖວຜູ້ທີ່ພົບ (T-088). |
| 16 | ຍ້າຍການຕັ້ງຄ່າກ້ອງໄປການຕັ້ງຄ່າ (ຫຼັງ MVP) | ຟອມຢູ່ `SettingsView`; ໜ້າກ້ອງສະແດງສະຫຼຸບ + ລິ້ງ (T-089). |
| 17 | ຮູບຕັດທີ່ດີທີ່ສຸດ (ຫຼັງ MVP) | ເກັບ/ແທນຮູບຕັດຕໍ່ຄົນຕໍ່ session ແລະ ສະແດງໃນ UI (T-090..T-092). |
| 18 | ເປີດຮູບເຕັມໃນແທັບໃໝ່ (ຫຼັງ MVP) | Crop thumbnail ເປັນລິ້ງ (T-093). |
| 19 | frame ເຕັມຄູ່ກັບຮູບຕັດ (ຫຼັງ MVP) | ເກັບ frame ເຕັມຄະແນນສູງສຸດ; ລິ້ງເປີດ frame (T-094..T-096). |
| 20 | ແກ້ສະຕຣີມຫຼັງສືບຕໍ່ (ຫຼັງ MVP) | nonce ໃນ MJPEG URL (T-097). |
| 21 | ໝວດທີ່ຈັດການໄດ້ (ຫຼັງ MVP) | ຕາຕະລາງ `categories`, CRUD, ບຸກຄົນໃຊ້ key ທີ່ມີຢູ່ (T-098..T-101). |
| 22 | ຂອບເຂດໝວດ (ຫຼັງ MVP) | `category?` ໃນການວິເຄາະຮູບ/ວິດີໂອ ແລະ session ກ້ອງ; ບັນທຶກ `category_used` (T-102..T-105). |
| 23 | ກ້ອງຄອມພິວເຕີ (ຫຼັງ MVP) | ແຫຼ່ງ `webcam` ໃນໜ້າ "ກ້ອງ" ດຽວກັນ, `source` ໃນ session, ບໍ່ມີ PTZ (T-106..T-109). |
| 24 | ກອບອ້ອມໃນວິດີໂອ ແລະ ກ້ອງ (ຫຼັງ MVP) | ກອບຕໍ່ frame ໃນ `video_frames`/`video_boxes` + SVG overlay; ກອບ/ປ້າຍແຕ້ມໃສ່ MJPEG (T-110..T-114). |
| 25 | ບັນທຶກຄັ້ງທຳອິດໃນ session ກ້ອງ (ຫຼັງ MVP) | ແຕ່ລະຄົນບັນທຶກຄັ້ງທຳອິດດຽວ, ບໍ່ອັບເດດ, overlay ຈາກ cache (T-115). |
| 26 | ຄວາມລຽນຂອງກອບ ແລະ autoplay (ຫຼັງ MVP) | ວິດີໂອ 3 fps, ກ້ອງ 0.4 s, overlay rAF, ຫຼິ້ນ muted ອັດຕະໂນມັດ (T-116). |
| 27 | ສາມໜ້າຕໍ່ເມນູ ແລະ ການຄົ້ນຫາ (ຫຼັງ MVP) | ລາຍການ/ສ້າງໃໝ່/ລາຍລະອຽດ ສຳລັບ Analyze, Video, Camera; `query?` ຝັ່ງ backend (T-117..T-120). |
| 28 | ໜ້າຫຼັກແບບກາດ ແລະ MIT (ຫຼັງ MVP) | ກາດ 6 ເມນູ, footer MIT License, ຈັນຍາບັນຢູ່ About (T-121..T-122). |
| 29 | ກ້ອງບຣາວເຊີ (ຫຼັງ MVP) | ແຫຼ່ງ `browser` ດ້ວຍ `getUserMedia` + `POST .../frame` + SVG overlay (T-123..T-126). |

---

## 7. ຄວາມສ່ຽງ ແລະ ການຫຼຸດຜ່ອນ

| ຄວາມສ່ຽງ | ຜົນກະທົບ | ການຫຼຸດຜ່ອນ |
|---|---|---|
| `insightface` ຕິດຕັ້ງບໍ່ໄດ້ (ເຄື່ອງມື build C++ ເທິງ Windows) | ສະກັດໂຄງການ | spike ໃນໄລຍະທີ 1; ເອນຈິນສຳຮອງຫຼັງ `FaceEngine` (dlib `face_recognition` ຫຼື `facenet-pytorch`). |
| ແລ່ນຄັ້ງທຳອິດດາວໂຫຼດໂມເດລໃຫຍ່ (~ຫຼາຍຮ້ອຍ MB) | ການຕິດຕັ້ງຊ້າ ຫຼື ອອບລາຍ | ຂຽນໃນ README; ໂຫຼດຕອນເລີ່ມ; health ລາຍງານຄວາມພ້ອມ. |
| Inference ຊ້າເທິງຮູບໃຫຍ່ | ບໍ່ຜ່ານ NFR-001 | ປັບຂະໜາດກ່ອນກວດຈັບ (AD-07); ວັດແທກໃນໄລຍະທີ 1 ແລະ ໄລຍະທີ 10. |
| ຄວາມແມ່ນຍຳຫຼຸດລົງສຳລັບຄົນໜ້າຄ້າຍ, ໜ້າກາກ, ຂ້າງ | ປ້າຍຜິດ | ປັບຂີດຈຳກັດ; UI ແກ້ໄຂ; ບັນທຶກຂໍ້ຈຳກັດ (E-03, E-13). |
| Uvicorn ຫຼາຍ worker ເຮັດໃຫ້ cache ຄັງຮູບໃນໜ່ວຍຄວາມຈຳເສຍ | ການຈັບຄູ່ລ້າສະໄໝ | ແລ່ນ worker ດຽວ; ຂຽນໄວ້ໃນເອກະສານ. |
| ການຖອດລະຫັດວິດີໂອຊ້າ ຫຼື codec ບໍ່ຮອງຮັບ | ເກີນ NFR-013 ຫຼື ລົ້ມເຫຼວ | ຈຳກັດ 30 s ແລະ ສຸ່ມ 3 fps (ປັບໄດ້); ປະຕິເສດ codec ທີ່ຖອດບໍ່ໄດ້ (E-19); ວັດແທກໃນ T-074. |
| ກ້ອງບໍ່ຕອບ ຫຼື RTSP/ONVIF ປິດ | ເລີ່ມ session ບໍ່ໄດ້ | 503 `CAMERA_UNAVAILABLE`; ຄຳແນະນຳເປີດ RTSP/ONVIF ໃນ README; ທົດສອບກ້ອງຈິງແລ້ວ (RTSP ຕອບ, ONVIF PTZ ຕອບ). |
| CPU ເກົ່າຮັບ 10 fps ບໍ່ໄດ້ພ້ອມ inference | ວິດີໂອກະຕຸກ ຫຼື ລາຍຊື່ຊ້າ | ໃຊ້ sub stream 896×512@10 fps; MJPEG ເປົ້າໝາຍ 8–10 fps; ຮັບຮູ້ທຸກໆ 0.4 s (ວັດແທກ 126–153 ms/frame ເທິງ i5-2410M; ຫາກ fps ຕ່ຳກວ່າ 8 ໃຫ້ເພີ່ມ interval ຫຼື ປັບ `VISAGE_CAMERA_DETECT_INTERVAL_SECONDS`). |
| ONVIF ບໍ່ມີ home/position feedback | ກ້ອງເຄື່ອນຄ້າງ ໄປຈາກຕຳແໜ່ງເດີມ | ປຸ່ມກົດຄ້າງ + `Stop` ທຸກຄັ້ງທີ່ປ່ອຍ ແລະ ຕອນຢຸດ session; UI ແຈ້ງໃຫ້ກັບໄປຕັ້ງດ້ວຍ app ຂອງກ້ອງ. |
| ຂໍ້ມູນກ້ອງ ຫຼື ພາບສົດຮົ່ວອອກ | ຄວາມປອດໄພ/ຄວາມເປັນສ່ວນຕົວ | IP/user/password ຢູ່ `backend/.env` (git-ignored) ແລະ ບໍ່ສົ່ງຫາ frontend; backend ຜູກ localhost; ບໍ່ເກັບຮູບ ແລະ ບໍ່ສົ່ງອອກພາຍນອກ. |
| CSV ມີຊື່ບຸກຄົນ (ຂໍ້ມູນສ່ວນຕົວ) | ການເຜີຍແຜ່ຂໍ້ມູນ | CSV ຖືກສ້າງ ແລະ ດາວໂຫຼດໃນເຄື່ອງເທົ່ານັ້ນ; UI ແຈ້ງໃຫ້ຜູ້ໃຊ້ຮັບຜິດຊອບການເຜີຍແຜ່; ບໍ່ສົ່ງອອກພາຍນອກ. |
| ລະຫັດຜ່ານກ້ອງຢູ່ໃນ SQLite ແບບ plaintext | ການຮົ່ວໄຫຼຖ້າໄຟລ໌ DB ຖືກຄັດລອກ | DB ຢູ່ localhost ແລະ git-ignored; API ບໍ່ສົ່ງກັບ/log; ໃຫ້ຜູ້ໃຊ້ປົກປ້ອງໄຟລ໌ `storage/visage.db` (NFR-015). |
| ຮູບໃບໜ້າຂອງຄົນທີ່ຖືກຮັບຮູ້ຖືກເກັບ | ຂໍ້ມູນສ່ວນຕົວໃນດິສ | ເກັບພາຍໃຕ້ `storage/sessions/` (git-ignored, localhost); ລຶບພ້ອມ session; ຜູ້ໃຊ້ຮັບຜິດຊອບການເຜີຍແຜ່. |
| Frame ເຕັມອາດມີຄົນອື່ນ/Unknown ຢູ່ພາບຫຼັງ | ຂໍ້ມູນສ່ວນຕົວເພີ່ມເຕີມ | ຜູ້ໃຊ້ຍອມຮັບ (A-15); ເກັບ localhost, git-ignored; ລຶບພ້ອມ session; ບໍ່ມີການສົ່ງອອກ. |
| ການ rebuild `persons` ເພື່ອເອົາ CHECK ອອກ | ຂໍ້ມູນເສຍຖ້າ migration ຜິດ | ສຳເນົາແຖວທັງໝົດ, ປິດ foreign keys ຊົ່ວຄາວ, `foreign_key_check` ຫຼັງ rebuild; ທົດສອບກັບ DB ທີ່ມີຂໍ້ມູນ. |
| ເພີ່ມຖັນ `category_used` ໃນສາມຕາຕະລາງ | ຜົນເກົ່າສະແດງ scope ຜິດ | ໃຊ້ `ALTER TABLE ... ADD COLUMN` ແບບ idempotent ໃນ `init_db` (ຄືກັບ `name`/`crop_path`/`frame_path`); NULL = ທັງໝົດ, ບໍ່ມີການປ່ຽນແຖວເດີມ. |
| webcam ບໍ່ພົບ, ຖືກໃຊ້ຢູ່ ຫຼື ຄ້າງເປີດຫຼັງ crash | ເລີ່ມ session ບໍ່ໄດ້ ຫຼື ກ້ອງຕິດຄ້າງ | 503 `CAMERA_UNAVAILABLE` (E-50); ປ່ອຍ device ໃນ stop/shutdown; ລອງ `CAP_DSHOW` ກ່ອນແລ້ວ fallback; ທົດສອບກັບ webcam ຈິງ (T-109). |
| ເພີ່ມຖັນ `source` ໃນ `camera_sessions` | ປະຫວັດ session ເດີມສະແດງແຫຼ່ງຜິດ | `ALTER TABLE ... ADD COLUMN source TEXT NOT NULL DEFAULT 'reolink'` ແບບ idempotent ໃນ `init_db`; ແຖວເດີມເປັນ `reolink`. |
| Overlay ວິດີໂອບໍ່ກົງກັບ letterbox | ກອບຜິດບ່ອນ | SVG overlay ໃຊ້ `viewBox` ຂອງວິດີໂອ ແລະ `preserveAspectRatio="xMidYMid meet"` ໃຫ້ກົງກັບ `<video>`; ທົດສອບ resize/seek (T-114). |
| ການແຕ້ມ overlay ເຮັດໃຫ້ MJPEG ຊ້າ | ຕ່ຳກວ່າ 8 fps | ແຕ້ມພຽງສຳເນົາ JPEG ຕໍ່ frame; ປັບກວາງກອບ/ປ້າຍນ້ອຍ; ວັດແທກ fps ໃນ T-114 (NFR-017). |
| ຟອນລາວບໍ່ພົບໃນ backend | ປ້າຍເປັນສີ່ຫຼ່ຽມ | ຊອກຫາ TTF ລາວໃນລະບົບ (Phetsarath OT/Noto Serif Lao/Lao UI) ແລະ TTF ໃນ `frontend/public/fonts/` (A-19); fallback OpenCV `putText` ແລະ ບັນທຶກເປັນຂໍ້ຈຳກັດ (E-62). |
| `video_frames`/`video_boxes` ສຳລັບການວິເຄາະເກົ່າ | ບໍ່ມີ overlay | ຕາຕະລາງໃໝ່ຖືກສ້າງດ້ວຍ `create_all`; ແຖວເກົ່າມີ `frames: []` (E-56); `video_analyses.width/height` ເພີ່ມແບບ idempotent (NULL). |
| ແຍກໜ້າເປັນ 3 ໜ້າ/ເມນູ | ການນຳທາງຊັບຊ້ອນ ຫຼື ເສຍທາງເດີມ | ຮັກສາ `/analyses/:id` ແລະ ເພີ່ມ redirect/route ສຳລັບ path ເດີມ; ແບ່ງ component ລາຍການ/ຄົ້ນຫາໃຊ້ຮ່ວມ; ທົດສອບ route ໃນ T-119/T-120. |
| LIKE wildcard ໃນ query ຜູ້ໃຊ້ | ຄົ້ນຫາຜິດ ຫຼື ຊ້າ | escape `%`/`_` ແລະ ໃຊ້ bound parameter; ທົດສອບ E-67. |
| ກ້ອງບຣາວເຊີຖືກບລັອກໃນ LAN HTTP | ເປີດກ້ອງບໍ່ໄດ້ | ສະແດງຂໍ້ຄວາມແນະນຳ https/localhost ຫຼື flag `--unsafely-treat-insecure-origin-as-secure` (A-21, E-70); UI ບໍ່ສ້າງ session ຈົນກວ່າກ້ອງຈະເປີດໄດ້ (E-71). |
| CHECK ເກົ່າຂອງ `camera_sessions.source` ບໍ່ມີ `browser` | ເລີ່ມ session browser ລົ້ມ | rebuild ຕາຕະລາງແບບ idempotent ໃນ `init_db` ເມື່ອພົບ CHECK ແຄບ, ຮັກສາແຖວເດີມ ແລະ ກວດ `foreign_key_check`. |
| ຮູບທົດສອບມີລິຂະສິດ ຫຼື ເປັນສ່ວນຕົວ | ບັນຫາທາງກົດໝາຍ / ຈັນຍາບັນ | ໃຊ້ຮູບທີ່ມີລິຂະສິດ ຫຼື ສ້າງເອງ; ບັນທຶກແຫຼ່ງໃນ `eval/README.md`; ເກັບຂໍ້ມູນທີ່ບໍ່ມີລິຂະສິດອອກຈາກ Git. |
