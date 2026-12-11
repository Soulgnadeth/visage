# Visage — ສະຖາປັດຕະຍະກຳ (MVP)

| ລາຍການ | ຄ່າ |
|---|---|
| ອີງໃສ່ | `requirements.md` v0.1 (FR-001 … FR-018, NFR-001 … NFR-012) |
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

### 1.3 ການຕັດສິນອອກແບບຫຼັກ

| ID | ການຕັດສິນ | ເຫດຜົນ / ການແລກປ່ຽນ |
|---|---|---|
| AD-01 | ໃຊ້ **InsightFace `buffalo_s`** (SCRFD-500M detector + MobileFaceNet 512-d embeddings) ເທິງ **ONNX Runtime CPU**. | ເລືອກໃນ T-009: 20 ໜ້າໃນ ~1.4 s ທຽບກັບ ~14.7 s ຂອງ `buffalo_l` ເທິງເຄື່ອງທົດສອບ i5-2410M, ໃນຂະນະທີ່ການແຍກລະຫວ່າງຄົນດຽວກັນ ແລະ ຄົນຕ່າງກັນຍັງແຂງ (0.71 ທຽບກັບ ≤ 0.04). ນ້ຳໜັກທີ່ຝຶກມາແລ້ວແມ່ນສຳລັບການຄົ້ນຄວ້າທີ່ບໍ່ແມ່ນການຄ້າ, ເໝາະກັບໂຄງການສຶກສາ. ຖ້າຕິດຕັ້ງຍາກເທິງ Windows: `face_recognition` (dlib) ຫຼື `facenet-pytorch`. |
| AD-02 | **ເອນຈິນໜ້າຢູ່ຫຼັງ interface** (`FaceEngine`). | ຕອບສະໜອງ NFR-009; ຊ່ວຍໃຫ້ປຽບທຽບໂມເດລໃນການປະເມີນໄດ້. |
| AD-03 | ເກັບເອັມເບດດິງເປັນ **float32 BLOB ໃນ SQLite**; ຄົ້ນຫາດ້ວຍ **ຄວາມຄ້າຍຄື cosine ແບບ brute-force** ເທິງເມທຣິກ NumPy ທີ່ cache ໃນໜ່ວຍຄວາມຈຳ. | ຄັງຮູບນ້ອຍ (A-07); ບໍ່ຕ້ອງການ vector DB. Cache ຖືກສ້າງຄືນຫຼັງທຸກການປ່ຽນແປງຂອງຄັງຮູບ. ຕ້ອງການ **ຂະບວນການ backend ດຽວ**. |
| AD-04 | ເກັບຮູບໄວ້ເທິງ **ດິສ**, ເກັບພຽງເສັ້ນທາງໃນ DB. | ເຮັດໃຫ້ DB ນ້ອຍ ແລະ ໄວ; ລຶບງ່າຍ (NFR-004). |
| AD-05 | ຄຳຮ້ອງຂໍການວິເຄາະແບບ **synchronous** (ບໍ່ມີ job queue). | ເປົ້າໝາຍ ≤ 10 s (NFR-001); ງ່າຍກວ່າ. ທົບທວນຄືນສະເພາະເມື່ອເວລາບໍ່ຜ່ານ. |
| AD-06 | ບັນທຶກ bounding box ເປັນ **ພິກເຊວຂອງຮູບຕົ້ນສະບັບ**; frontend ປັບຂະໜາດໃນ SVG/canvas overlay. | ກອບຍັງກົງກັນໃນທຸກຂະໜາດການສະແດງ (NFR-007). |
| AD-07 | ການກວດຫາແລ່ນເທິງສຳເນົາທີ່ປັບໃຫ້ດ້ານຍາວ ≤ 1600 px; ກອບຖືກແປງກັບຄືນ. | ຄວບຄຸມເວລາ inference (NFR-001). |
| AD-08 | ການຈັບຄູ່: ຕໍ່ບຸກຄົນໃຫ້ເອົາ **ຄວາມຄ້າຍຄືສູງສຸດ** ໃນບັນດາຮູບອ້າງອິງ; ຈາກນັ້ນ **greedy ໜຶ່ງຕໍ່ໜຶ່ງ** ພາຍໃນຮູບດຽວ. | ແກ້ Q-01 ແລະ E-04. |
| AD-09 | ຊື່ໂມເດລ ແລະ ຂີດຈຳກັດຖືກບັນທຶກໃນແຕ່ລະການວິເຄາະ. | NFR-011, ຜົນທີ່ສາມາດເຮັດຊ້ຳໄດ້. |
| AD-10 | schema ຖືກສ້າງຕອນເລີ່ມ (`create_all`) ໃນ MVP; ສາມາດເພີ່ມ Alembic ພາຍຫຼັງ. | ການຕິດຕັ້ງໜ້ອຍລົງສຳລັບໂຄງການນ້ອຍ. |
| AD-11 | SQLite pragmas: `foreign_keys=ON`, `journal_mode=WAL`. | ການລຶບ cascade ເຮັດວຽກ; ການອ່ານບໍ່ຖືກບລັອກຈາກການຂຽນ. |
| AD-12 | ໄຟລ໌ທີ່ອັບໂຫຼດຖືກເສີບຜ່ານ **static mount `/media`** ດ້ວຍຊື່ໄຟລ໌ UUID ແບບສຸ່ມ. | ງ່າຍສຳລັບການໃຊ້ໃນ localhost; ຜູ້ໃຊ້ບໍ່ສາມາດກຳນົດເສັ້ນທາງ (NFR-006). |
| AD-13 | ໂຫຼດ InsightFace ດ້ວຍ `allowed_modules=["detection", "recognition"]`. | ໂມເດລ landmark/genderage ບໍ່ຖືກໃຊ້ໂດຍ Visage ແລະ ເພີ່ມເວລາ latency ຕໍ່ໜ້າ (T-008). |
| AD-14 | ການວິເຄາະວິດີໂອໃຊ້ **ການສຸ່ມ 1 frame ຕໍ່ວິນາທີ** (≤ 30 s) ແລະ ຜົນອອກເປັນ **ສະຫຼຸບຕໍ່ບຸກຄົນ**; ຄຳຮ້ອງຂໍເປັນ synchronous. | ຄວບຄຸມເວລາ ≤ 30 s (NFR-013) ແລະ ຄວາມງ່າຍ; ບໍ່ມີ tracking ຫຼື ການເຂົ້າລະຫັດວິດີໂອໃໝ່. |
| AD-15 | ຖອດລະຫັດວິດີໂອດ້ວຍ **OpenCV (`opencv-python-headless`)**; ເກັບໄຟລ໌ເດີມໄວ້ຫຼິ້ນ. | ຮອງຮັບ MP4/WebM/MOV ໂດຍບໍ່ຕ້ອງ ffmpeg ພາຍນອກ; ບໍ່ re-encode (E-21). |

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
| `AnalyzeView` | ໜ້າສຳລັບອັບໂຫຼດ → ຜົນ. ບັນຈຸຕົວອັບໂຫຼດ, overlay, ລາຍການໜ້າ ແລະ ລາຍການປະຫວັດຢູ່ລຸ່ມ. | 001–007, 015 |
| `ImageUploader` | ເລືອກໄຟລ໌ / ລາກ-ວາງ, ກວດປະເພດ ແລະ ຂະໜາດເບື້ອງຕົ້ນຝ່າຍລູກຄ້າ, ສະຖານະກຳລັງໂຫຼດ. | 001, 002 |
| `FaceOverlay` | ແຕ້ມຮູບ; ກອບ ແລະ ປ້າຍຖືກເຊື່ອງໄວ້ຈົນກວ່າຈະ hover/focus ແຖວ ຫຼື ພື້ນທີ່ໜ້າ, ຫຼື ເປີດ toggle "ສະແດງກອບທັງໝົດ"; ຄລິກເພື່ອເລືອກ. | 004, 006 |
| `FaceList` | ລາຍການໜ້າຂ້າງທີ່ມີຊື່, ຄະແນນ ແລະ ການກະທຳ (ກຳນົດ, ແກ້ໄຂ). | 006, 013, 014 |
| `AssignFaceDialog` | ເລືອກບຸກຄົນທີ່ມີຢູ່ ຫຼື ສ້າງໃໝ່; ຊ່ອງ "Add as reference"; "Mark Unknown". | 013, 014 |
| `PersonsView` | ລາຍຊື່/ຄົ້ນຫາ/ກັ່ນຕອງບຸກຄົນ; ປຸ່ມສ້າງ. | 008, 010 |
| `PersonDetailView` | ແກ້ໄຂບຸກຄົນ, ສະແດງ/ເພີ່ມ/ລຶບຮູບອ້າງອິງ, ລຶບບຸກຄົນ. | 009, 011, 012 |
| `PersonForm`, `ReferenceUploader` | ແບບຟອມທີ່ມີການກວດສອບ ແລະ ສະແດງຜົນຕໍ່ໄຟລ໌. | 008, 009 |
| `AnalysisDetailView` | ໜ້າລາຍລະອຽດສຳລັບ deep link: overlay ດຽວກັນ ແລະ ການລຶບ. | 016, 017 |
| `VideoView` | ອັບໂຫຼດວິດີໂອ, ສະຖານະກຳລັງໂຫຼດ, ເຄື່ອງຫຼິ້ນ + ລາຍຊື່ບຸກຄົນ/Unknown ພ້ອມໄລຍະເວລາ. | 019–021 |
| `SettingsView` | ແກ້ໄຂຂີດຈຳກັດການຈັບຄູ່; ສະແດງຄຳປະກາດດ້ານຈັນຍາບັນ. | 018, NFR-005 |
| `ConfirmDialog`, `ToastHost` | ການຢືນຢັນ ແລະ ຂໍ້ຄວາມຜິດພາດ/ສຳເລັດທີ່ໃຊ້ຮ່ວມ. | 012, 017 |
| ໄຄເລນ `api/` | ໜຶ່ງໂມດູນຕໍ່ໜຶ່ງຊັບພະຍາກອນ; ແປງລະຫັດຂໍ້ຜິດພາດເປັນຂໍ້ຄວາມ. | ທັງໝົດ |
| ຄັງຂໍ້ມູນ Pinia | `persons`, `analyses`, `settings`; cache ແລະ ສະຖານະກຳລັງໂຫຼດ/ຂໍ້ຜິດພາດ. | ທັງໝົດ |

### 2.2 ສ່ວນຫຼັງ (FastAPI)

| ຊັ້ນ / ໂມດູນ | ໜ້າທີ່ |
|---|---|
| **Routers** (`api/v1/*`) | HTTP ເທົ່ານັ້ນ: ແຍກອິນພຸດ, ເອີ້ນ service, ສ້າງຮູບຮ່າງການຕອບສະໜອງ, ແປງຂໍ້ຜິດພາດ. ບໍ່ມີໂລຈິກທຸລະກິດ. |
| **Schemas** (Pydantic) | ກວດສອບ request/response ແລະ ເອກະສານ OpenAPI. |
| **AnalysisService** | ປະສານງານ ການກວດສອບການອັບໂຫຼດ → engine → matching → ການເກັບ; ແກ້ໄຂປ້າຍ; ການລຶບ. |
| **VideoService** | ກວດສອບວິດີໂອ, ຖອດລະຫັດ, ສຸ່ມ frame 1 fps, ເອີ້ນ engine + matching, ລວມຜົນຕໍ່ບຸກຄົນ, ບັນທຶກ/ລຶບ. |
| **PersonService** | CRUD ບຸກຄົນ ແລະ ຮູບອ້າງອິງ; ກວດສອບ "ໜ້າພໍດີໜຶ່ງໜ້າ"; ໂຫຼດດັດຊະນີຄັງຮູບໃໝ່. |
| **FaceEngine** (interface) + `InsightFaceEngine` | ໂຫຼດໂມເດລຄັ້ງດຽວຕອນເລີ່ມ; `detect_and_embed(image)` ສົ່ງກອບ, ຄະແນນ, ເອັມເບດດິງ. |
| **GalleryIndex** | ຖືເມທຣິກເອັມເບດດິງ ແລະ array ຂອງ ID ບຸກຄົນ; `match()` ດ້ວຍຂີດຈຳກັດ ແລະ ໂລຈິກໜຶ່ງຕໍ່ໜຶ່ງ; `invalidate()` ເມື່ອຄັງຮູບປ່ຽນ. |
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
│   │   │   └── setting.py
│   │   ├── schemas/
│   │   │   ├── person.py
│   │   │   ├── analysis.py
│   │   │   ├── video.py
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
│   │   │       └── settings.py
│   │   ├── services/
│   │   │   ├── face_engine.py        # interface + InsightFaceEngine
│   │   │   ├── gallery_index.py
│   │   │   ├── analysis_service.py
│   │   │   ├── video_service.py      # decode + 1 fps sampling + aggregation (Phase 11)
│   │   │   ├── person_service.py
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
│       ├── api/                      # http client, persons, analyses, settings
│       ├── stores/                   # persons, analyses, settings
│       ├── views/                    # Home, About, Analyze, Video, AnalysisDetail, Persons, PersonDetail, Settings
│       ├── components/               # ImageUploader, FaceOverlay, FaceList, AssignFaceDialog, ...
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
- **ລະຫັດຂໍ້ຜິດພາດ (HTTP → code):** 400 `BAD_REQUEST`; 404 `NOT_FOUND`; 409 `DUPLICATE_NAME`; 413 `FILE_TOO_LARGE`; 415 `UNSUPPORTED_MEDIA`; 422 `VALIDATION_ERROR`, `NO_FACE`, `MULTIPLE_FACES`, `IMAGE_TOO_LARGE_PIXELS`, `VIDEO_TOO_LONG`; 503 `MODEL_NOT_READY`; 500 `INTERNAL_ERROR`.

### 4.2 ຕາຕະລາງປາຍທາງ

| # | ວິທີ ແລະ ເສັ້ນທາງ | ຈຸດປະສົງ | ຄຳຮ້ອງຂໍ | ການຕອບສະໜອງ | FRs |
|---|---|---|---|---|---|
| 1 | `GET /health` | ສະຖານະບໍລິການ ແລະ ໂມເດລ. | – | `status`, `model_ready`, `model_name` | E-16 |
| 2 | `POST /analyses` | ອັບໂຫຼດ ແລະ ວິເຄາະຮູບ. | multipart `image` | 201 ການວິເຄາະ (ພ້ອມໜ້າ) | 001–007, 015 |
| 3 | `GET /analyses` | ລາຍການປະຫວັດ, ໃໝ່ສຸດກ່ອນ. | `page`, `page_size` | ລາຍການການວິເຄາະສະຫຼຸບແບ່ງໜ້າ | 015 |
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
| 16 | `POST /video-analyses` | ອັບໂຫຼດ ແລະ ວິເຄາະວິດີໂອ (≤ 30 s). | multipart `video` | 201 ການວິເຄາະວິດີໂອ (ພ້ອມບຸກຄົນ) | 019–021 |
| 17 | `GET /video-analyses` | ລາຍການການວິເຄາະວິດີໂອ, ໃໝ່ສຸດກ່ອນ. | `page`, `page_size` | ລາຍການສະຫຼຸບແບ່ງໜ້າ | 021 |
| 18 | `GET /video-analyses/{id}` | ໜຶ່ງການວິເຄາະວິດີໂອພ້ອມບຸກຄົນ. | – | ລາຍລະອຽດ | 021 |
| 19 | `DELETE /video-analyses/{id}` | ລຶບການວິເຄາະວິດີໂອ ແລະ ໄຟລ໌. | – | 204 | 021 |
| – | `GET /media/{path}` | ໄຟລ໌ຮູບສະຖິຕິ (ບໍ່ຢູ່ພາຍໃຕ້ `/api`). | – | ໄບຕ໌ຂອງຮູບ | 004, 010 |

### 4.3 ຮູບຮ່າງການຕອບສະໜອງຫຼັກ (ລາຍການຟິລດ໌)

**ການວິເຄາະ (Analysis)**
`id`, `image_url`, `thumb_url`, `original_filename`, `width`, `height`, `face_count`, `faces_skipped`, `model_name`, `threshold_used`, `inference_ms`, `created_at`, `faces[]`

**ໜ້າ (Face)**
`id`, `bbox {x, y, w, h}` (ພິກເຊວຂອງຮູບຕົ້ນສະບັບ), `det_score`, `person {id, name, category}` ຫຼື `null`, `similarity` ຫຼື `null`, `label_status` (`auto_matched`, `auto_unknown`, `manual_assigned`, `manual_unknown`)

**ບຸກຄົນ (ສະຫຼຸບ)**
`id`, `name`, `category`, `reference_count`, `thumb_url`, `created_at`

**ບຸກຄົນ (ລາຍລະອຽດ)**
ຟິລດ໌ສະຫຼຸບ + `notes`, `references[] {id, image_url, thumb_url, created_at}`

**ການວິເຄາະວິດີໂອ (VideoAnalysis, Phase 11)**
`id`, `video_url`, `thumb_url`, `original_filename`, `duration_ms`, `sampled_fps`, `frames_analyzed`, `model_name`, `threshold_used`, `inference_ms`, `created_at`, `people[]`

**ບຸກຄົນໃນວິດີໂອ (VideoPerson)**
`person {id, name, category}` ຫຼື `null` (Unknown), `frames_seen`, `best_similarity`, `first_seen_ms`, `last_seen_ms`, `crop_url`

### 4.4 ໝາຍເຫດການເຮັດວຽກ
- `POST /analyses` ເປັນແບບ atomic: ຫຼື ການວິເຄາະ, ໜ້າ ແລະ ໄຟລ໌ມີຢູ່ທັງໝົດ, ຫຼື ບໍ່ມີເລີຍ (NFR-010).
- ຖ້າການກວດພົບໜ້າຫຼາຍກວ່າ `max_faces`, ຈະເກັບພຽງ `max_faces` ອັນທຳອິດ; `faces_skipped` ບັນທຶກຈຳນວນທີ່ເຫຼືອ ແລະ UI ຈະສະແດງການແຈ້ງ (E-02).
- `PUT .../label` ທີ່ມີ `person_id = null` ແລະ ບໍ່ມີ `new_person` ໝາຍເຖິງ "Mark as Unknown" ແລະ ຈະບໍ່ສົນໃຈ `add_as_reference` (Q-05). ຖ້າມີບຸກຄົນ ແລະ `add_as_reference = true`, ຮູບຕັດໜ້າ ແລະ ເອັມເບດດິງທີ່ເກັບໄວ້ຈະກາຍເປັນຮູບອ້າງອິງໃໝ່, ແລະ ດັດຊະນີຄັງຮູບຈະຖືກໂຫຼດໃໝ່.
- ການປ່ຽນຂີດຈຳກັດມີຜົນຕໍ່ການວິເຄາະໃນອະນາຄົດເທົ່ານັ້ນ (E-12).
- ການລຶບບຸກຄົນຈະຕັ້ງ `faces.person_id` ເປັນ null; UI ສະແດງ "ບໍ່ຮູ້ຈັກ" (E-11).
- `POST /video-analyses` ເປັນ atomic ຄືກັນ; ບໍ່ມີແຖວຕໍ່ frame — ພຽງແຕ່ຜົນລວມຕໍ່ບຸກຄົນ (AD-14).
- ວິດີໂອຖືກສຸ່ມ 1 fps ແລະ ສຽງຖືກລະເວັ້ນ; ໄຟລ໌ເດີມຖືກເກັບໄວ້ຫຼິ້ນ (E-21).
- ການລຶບບຸກຄົນຈະຕັ້ງ `video_people.person_id` ເປັນ null; UI ສະແດງ "ບໍ່ຮູ້ຈັກ" (E-22).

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
    SETTINGS {
        text key PK
        text value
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
        int sampled_fps
        int frames_analyzed
        text model_name
        real threshold_used
        int inference_ms
        datetime created_at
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
```

### 5.2 ລາຍລະອຽດຕາຕະລາງ

**`persons`**
| ຖັນ | ປະເພດ | ຂໍ້ຈຳກັດ |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NOT NULL, UNIQUE, ບໍ່ສົນຕົວພິມໃຫຍ່-ນ້ອຍ (`COLLATE NOCASE`) |
| category | TEXT | NOT NULL, CHECK ໃນ (`artist`, `football_player`, `other`) |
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
| sampled_fps | INTEGER | NOT NULL, ຄ່າເລີ່ມຕົ້ນ 1 |
| frames_analyzed | INTEGER | NOT NULL, ≥ 0 |
| model_name | TEXT | NOT NULL |
| threshold_used | REAL | NOT NULL, 0–1 |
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

**`settings`**
| ຄີ | ຄ່າເລີ່ມຕົ້ນ | ກົດ |
|---|---|---|
| `match_threshold` | 0.40 (ເລືອກໃນ T-061 ຈາກການກວາດຫາໃນ T-060) | 0.00–1.00 |
| `max_upload_mb` | 10 | ອ່ານໄດ້ຢ່າງດຽວໃນ MVP |
| `max_faces` | 50 | ອ່ານໄດ້ຢ່າງດຽວໃນ MVP |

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
```
ການລຶບແຖວ DB ຈະກະຕຸ້ນການລຶບໄຟລ໌ຂອງມັນ; `cleanup_orphans.py` ຈະຊອກຫາສິ່ງທີ່ຕົກຄ້າງ.

### 5.4 ກົດລະບຽບຄວາມສົມບູນ
- ບັງຄັບ foreign keys (`PRAGMA foreign_keys=ON`).
- ເອັມເບດດິງຕ້ອງມີມິຕິທີ່ຄາດຫວັງ ແລະ `model_name` ດຽວກັນກັບ engine ທີ່ແລ່ນຢູ່; ດັດຊະນີຄັງຮູບຈະບໍ່ສົນໃຈ ຫຼື ທຳຄືນແຖວຈາກໂມເດລອື່ນ.
- ລຶບບຸກຄົນ → ຮູບອ້າງອິງ cascade; ໜ້າຍັງຄົງແຖວໄວ້ດ້ວຍ `person_id = NULL`.
- ລຶບບຸກຄົນ → `video_people.person_id` ກາຍເປັນ NULL (Phase 11, E-22); ການວິເຄາະວິດີໂອບໍ່ຖືກຄິດໄລ່ຄືນ (E-12).

---

## 6. ລຳດັບການຈັດຕັ້ງປະຕິບັດ (ສະຫຼຸບ)

ລາຍການກວດສອບລາຍລະອຽດຢູ່ໃນ **`task.md`**. ລຳດັບຖືກເລືອກເພື່ອຫຼຸດຄວາມສ່ຽງດ້ານໂມເດລກ່ອນ, ຈາກນັ້ນສ້າງ backend ຈາກລຸ່ມຂຶ້ນເທິງ, ແລ້ວຈຶ່ງສ້າງ UI.

| ໄລຍະ | ເປົ້າໝາຍ | ເງື່ອນໄຂອອກ |
|---|---|---|
| 0 | Repo, ເຄື່ອງມື, ສະພາບແວດລ້ອມ | backend ແລະ frontend ເລີ່ມໄດ້ ແລະ ຕອບສະໜອງໄດ້. |
| 1 | **spike ເອນຈິນໜ້າ** (ຄວາມສ່ຽງກ່ອນ) | ສະຄຣິບກວດພົບໜ້າ ແລະ ປຽບທຽບສອງຮູບເທິງເຄື່ອງຂອງທ່ານພາຍໃນງົບເວລາ. |
| 2 | ພື້ນຖານ backend: ການຕັ້ງຄ່າ, DB, ໂມເດລ, ຂໍ້ຜິດພາດ, health | `/health` ລາຍງານໂມເດລພ້ອມ; ຕາຕະລາງຖືກສ້າງ. |
| 3 | API ຄັງຮູບ: ບຸກຄົນ + ຮູບອ້າງອິງ | FR-008 … FR-012 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 4 | API ການວິເຄາະ: ອັບໂຫຼດ, ກວດຫາ, ຈັບຄູ່, ບັນທຶກ | FR-001 … FR-007, FR-015 … FR-017 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 5 | API ການແທັກ, ການແກ້ໄຂ, ການຕັ້ງຄ່າ | FR-013, FR-014, FR-018 ເຮັດວຽກຜ່ານການທົດສອບ API. |
| 6 | ພື້ນຖານ frontend: routing, ໄຄເລນ API, ຄັງຂໍ້ມູນ, layout | ໜ້າຕ່າງໆສະແດງຜົນ ແລະ ເອີ້ນ API. |
| 7 | UI: ບຸກຄົນ ແລະ ຮູບອ້າງອິງ | US-005 … US-008 ຜ່ານດ້ວຍມື. |
| 8 | UI: ວິເຄາະ, overlay, ກຳນົດ/ແກ້ໄຂ | US-001 … US-004, US-009, US-010 ຜ່ານດ້ວຍມື. |
| 9 | UI: ປະຫວັດ ແລະ ການຕັ້ງຄ່າ | US-011 … US-013 ຜ່ານດ້ວຍມື. |
| 10 | ການປະເມີນ, ການເຮັດໃຫ້ແຂງແກ່ນ, ເອກະສານ | ລາຍງານຕົວຊີ້ວັດສຳເລັດ; ການກວດ NFR ສຳເລັດ; README ຄົບ. |
| 11 | ການວິເຄາະວິດີໂອ (ຫຼັງ MVP) | ອັບໂຫຼດວິດີໂອ ≤ 30 s ແລ້ວໄດ້ສະຫຼຸບຕໍ່ບຸກຄົນ (T-070..T-074). |

---

## 7. ຄວາມສ່ຽງ ແລະ ການຫຼຸດຜ່ອນ

| ຄວາມສ່ຽງ | ຜົນກະທົບ | ການຫຼຸດຜ່ອນ |
|---|---|---|
| `insightface` ຕິດຕັ້ງບໍ່ໄດ້ (ເຄື່ອງມື build C++ ເທິງ Windows) | ສະກັດໂຄງການ | spike ໃນໄລຍະທີ 1; ເອນຈິນສຳຮອງຫຼັງ `FaceEngine` (dlib `face_recognition` ຫຼື `facenet-pytorch`). |
| ແລ່ນຄັ້ງທຳອິດດາວໂຫຼດໂມເດລໃຫຍ່ (~ຫຼາຍຮ້ອຍ MB) | ການຕິດຕັ້ງຊ້າ ຫຼື ອອບລາຍ | ຂຽນໃນ README; ໂຫຼດຕອນເລີ່ມ; health ລາຍງານຄວາມພ້ອມ. |
| Inference ຊ້າເທິງຮູບໃຫຍ່ | ບໍ່ຜ່ານ NFR-001 | ປັບຂະໜາດກ່ອນກວດຫາ (AD-07); ວັດແທກໃນໄລຍະທີ 1 ແລະ ໄລຍະທີ 10. |
| ຄວາມແມ່ນຍຳຫຼຸດລົງສຳລັບຄົນໜ້າຄ້າຍ, ໜ້າກາກ, ຂ້າງ | ປ້າຍຜິດ | ປັບຂີດຈຳກັດ; UI ແກ້ໄຂ; ບັນທຶກຂໍ້ຈຳກັດ (E-03, E-13). |
| Uvicorn ຫຼາຍ worker ເຮັດໃຫ້ cache ຄັງຮູບໃນໜ່ວຍຄວາມຈຳເສຍ | ການຈັບຄູ່ລ້າສະໄໝ | ແລ່ນ worker ດຽວ; ຂຽນໄວ້ໃນເອກະສານ. |
| ການຖອດລະຫັດວິດີໂອຊ້າ ຫຼື codec ບໍ່ຮອງຮັບ | ເກີນ NFR-013 ຫຼື ລົ້ມເຫຼວ | ຈຳກັດ 30 s ແລະ 1 fps; ປະຕິເສດ codec ທີ່ຖອດບໍ່ໄດ້ (E-19); ວັດແທກໃນ T-074. |
| ຮູບທົດສອບມີລິຂະສິດ ຫຼື ເປັນສ່ວນຕົວ | ບັນຫາທາງກົດໝາຍ / ຈັນຍາບັນ | ໃຊ້ຮູບທີ່ມີລິຂະສິດ ຫຼື ສ້າງເອງ; ບັນທຶກແຫຼ່ງໃນ `eval/README.md`; ເກັບຂໍ້ມູນທີ່ບໍ່ມີລິຂະສິດອອກຈາກ Git. |
