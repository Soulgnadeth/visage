# Visage — Architecture (MVP)

| Item | Value |
|---|---|
| Based on | `requirements.md` v0.1 (FR-001 … FR-018, NFR-001 … NFR-012) |
| Stack | Vue 3 + Vite + TypeScript, FastAPI, SQLite |
| Version / Date | 0.1 draft / 2026-12-09 |

---

## 1. Architecture Overview

### 1.1 Style
A **local, single-process, three-tier web app**: a Vue 3 single-page app talks to a FastAPI REST API; the API uses a face engine (pretrained model on CPU), SQLite for metadata and embeddings, and the local file system for images.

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

### 1.2 Core flow: analyze an image (FR-001 … FR-007, FR-015)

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

### 1.3 Key design decisions

| ID | Decision | Rationale / trade-off |
|---|---|---|
| AD-01 | Use **InsightFace `buffalo_s`** (SCRFD-500M detector + MobileFaceNet 512-d embeddings) on **ONNX Runtime CPU**. | Chosen in T-009: 20 faces in ~1.4 s vs ~14.7 s for `buffalo_l` on the i5-2410M test machine, while same/different-person separation stayed strong (0.71 vs ≤ 0.04). Pretrained weights are for non-commercial research, which fits a study project. Fallback if install is hard on Windows: `face_recognition` (dlib) or `facenet-pytorch`. |
| AD-02 | **Face engine behind an interface** (`FaceEngine`). | Satisfies NFR-009; lets you compare models in the evaluation. |
| AD-03 | Store embeddings as **float32 BLOBs in SQLite**; search by **brute-force cosine similarity** on a NumPy matrix cached in memory. | Gallery is small (A-07); no vector DB needed. Cache is rebuilt after any gallery change. Requires **one backend worker process**. |
| AD-04 | Store images on **disk**, only paths in the DB. | Keeps the DB small and fast; easy deletion (NFR-004). |
| AD-05 | **Synchronous** analysis request (no job queue). | Target ≤ 10 s (NFR-001); simpler. Revisit only if timing fails. |
| AD-06 | Bounding boxes saved in **original-image pixel coordinates**; the frontend scales them in an SVG/canvas overlay. | Boxes stay aligned at any display size (NFR-007). |
| AD-07 | Detection runs on a copy resized to ≤ 1600 px (long side); boxes are mapped back. | Controls inference time (NFR-001). |
| AD-08 | Matching: per Person take the **max** similarity over its references; then **greedy one-to-one** assignment inside one image. | Resolves Q-01 and E-04. |
| AD-09 | Model name and threshold are saved in each analysis. | NFR-011, reproducible results. |
| AD-10 | Schema created at startup (`create_all`) in MVP; Alembic can be added later. | Less setup for a small project. |
| AD-11 | SQLite pragmas: `foreign_keys=ON`, `journal_mode=WAL`. | Cascade deletes work; reads are not blocked by writes. |
| AD-12 | Uploaded files served through a **static `/media` mount** using random UUID file names. | Simple for localhost use; no path input from users (NFR-006). |
| AD-13 | Load InsightFace with `allowed_modules=["detection", "recognition"]`. | Landmark/genderage models are unused by Visage and add per-face latency (T-008). |

### 1.4 Technology list

| Layer | Choices |
|---|---|
| Frontend | Vue 3 (Composition API), Vite, TypeScript, Vue Router, Pinia, `fetch`/Axios, plain CSS (or Tailwind), Vitest |
| Backend | Python 3.11+, FastAPI, Uvicorn (1 worker), Pydantic v2, pydantic-settings, SQLAlchemy 2.0, Pillow, NumPy, onnxruntime, insightface, python-multipart, pytest, httpx |
| Data | SQLite file + local folders |
| Tooling | Ruff, Black (optional), ESLint, Prettier, Git |

---

## 2. Component Responsibilities

### 2.1 Frontend (Vue 3)

| Component | Responsibility | FRs |
|---|---|---|
| `AnalyzeView` | Page for upload → result. Hosts uploader, overlay, face list. | 001–007 |
| `ImageUploader` | File picker / drag-drop, client-side type and size pre-check, loading state. | 001, 002 |
| `FaceOverlay` | Draws the image with scalable boxes and labels; hover/click syncs with the list. | 004, 006 |
| `FaceList` | Side list of faces with name, score, and actions (assign, correct). | 006, 013, 014 |
| `AssignFaceDialog` | Choose existing Person or create new; "Add as reference" checkbox; "Mark Unknown". | 013, 014 |
| `PersonsView` | List/search/filter people; create button. | 008, 010 |
| `PersonDetailView` | Edit person, show/add/delete reference photos, delete person. | 009, 011, 012 |
| `PersonForm`, `ReferenceUploader` | Forms with validation and per-file result display. | 008, 009 |
| `HistoryView` / `AnalysisDetailView` | List past analyses; reopen with the same overlay; delete. | 015–017 |
| `SettingsView` | Edit match threshold; show ethics notice. | 018, NFR-005 |
| `ConfirmDialog`, `ToastHost` | Shared confirmation and error/success messages. | 012, 017 |
| `api/` client | One module per resource; maps error codes to messages. | all |
| Pinia stores | `persons`, `analyses`, `settings`; cache and loading/error state. | all |

### 2.2 Backend (FastAPI)

| Layer / Module | Responsibility |
|---|---|
| **Routers** (`api/v1/*`) | HTTP only: parse input, call a service, shape the response, map errors. No business logic. |
| **Schemas** (Pydantic) | Request/response validation and OpenAPI docs. |
| **AnalysisService** | Orchestrates upload validation → engine → matching → persistence; label correction; deletion. |
| **PersonService** | Person and reference-photo CRUD; validates "exactly one face"; refreshes the gallery index. |
| **FaceEngine** (interface) + `InsightFaceEngine` | Load model once at startup; `detect_and_embed(image)` returns boxes, scores, embeddings. |
| **GalleryIndex** | Holds the embedding matrix and person-id array; `match()` with threshold and one-to-one logic; `invalidate()` on gallery changes. |
| **StorageService** | Save/delete image files and thumbnails with UUID names; build URLs; cleanup on rollback. |
| **SettingsService** | Read/write settings (threshold) with range validation. |
| **Models** (SQLAlchemy) | Table mappings and constraints. |
| **core/** | Config (`.env`), logging with request timing, error classes and handlers. |
| **db/** | Engine, session dependency, startup init and SQLite pragmas. |

### 2.3 Cross-cutting rules
- All writes to DB and disk go through services; failures roll back the transaction and remove partial files (NFR-010).
- Inference is CPU-bound, so endpoints that run it are plain (non-async) functions and run in FastAPI's thread pool.
- Errors use one JSON shape: `{ "error": { "code", "message", "details?" } }`.

---

## 3. Folder Structure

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
│   │   │   └── setting.py
│   │   ├── schemas/
│   │   │   ├── person.py
│   │   │   ├── analysis.py
│   │   │   ├── setting.py
│   │   │   └── common.py         # error shape, pagination
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   ├── router.py
│   │   │   └── v1/
│   │   │       ├── health.py
│   │   │       ├── persons.py
│   │   │       ├── analyses.py
│   │   │       └── settings.py
│   │   ├── services/
│   │   │   ├── face_engine.py        # interface + InsightFaceEngine
│   │   │   ├── gallery_index.py
│   │   │   ├── analysis_service.py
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
│       ├── thumbs/                   # analysis + reference thumbnails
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
│       ├── views/                    # Analyze, History, AnalysisDetail, Persons, PersonDetail, Settings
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

## 4. API Endpoints

Base path `/api/v1`. JSON unless noted. Image files are served from `/media/...`.

### 4.1 Conventions
- **Pagination:** `page` (default 1), `page_size` (default 20, max 100). Responses: `items`, `total`, `page`, `page_size`.
- **Error codes (HTTP → code):** 400 `BAD_REQUEST`; 404 `NOT_FOUND`; 409 `DUPLICATE_NAME`; 413 `FILE_TOO_LARGE`; 415 `UNSUPPORTED_MEDIA`; 422 `VALIDATION_ERROR`, `NO_FACE`, `MULTIPLE_FACES`, `IMAGE_TOO_LARGE_PIXELS`; 503 `MODEL_NOT_READY`; 500 `INTERNAL_ERROR`.

### 4.2 Endpoint table

| # | Method & Path | Purpose | Request | Response | FRs |
|---|---|---|---|---|---|
| 1 | `GET /health` | Service and model status. | – | `status`, `model_ready`, `model_name` | E-16 |
| 2 | `POST /analyses` | Upload and analyze an image. | multipart `image` | 201 Analysis (with faces) | 001–007, 015 |
| 3 | `GET /analyses` | History list, newest first. | `page`, `page_size` | Paged list of Analysis summaries | 015 |
| 4 | `GET /analyses/{id}` | One analysis with faces. | – | Analysis (with faces) | 016 |
| 5 | `DELETE /analyses/{id}` | Delete analysis and files. | – | 204 | 017 |
| 6 | `PUT /analyses/{id}/faces/{face_id}/label` | Assign, correct, or mark a face Unknown. | `person_id` (nullable) **or** `new_person {name, category}`; `add_as_reference` (bool) | Updated Face | 013, 014 |
| 7 | `GET /persons` | List people. | `query`, `category`, `page`, `page_size` | Paged list of Person summaries | 010 |
| 8 | `POST /persons` | Create person. | `name`, `category`, `notes?` | 201 Person | 008 |
| 9 | `GET /persons/{id}` | Person with reference photos. | – | Person detail | 010 |
| 10 | `PATCH /persons/{id}` | Edit name/category/notes. | partial fields | Person | 011 |
| 11 | `DELETE /persons/{id}` | Delete person + references. | – | 204 | 012 |
| 12 | `POST /persons/{id}/references` | Add reference photos (batch, max 10 files). | multipart `files[]` | 200 per-file results: `accepted[]`, `rejected[] {filename, code, message}` | 009 |
| 13 | `DELETE /persons/{id}/references/{ref_id}` | Delete one reference photo. | – | 204 | 012 |
| 14 | `GET /settings` | Read settings. | – | `match_threshold`, `max_upload_mb`, `max_faces` | 018 |
| 15 | `PUT /settings` | Update threshold. | `match_threshold` (0–1) | Settings | 018 |
| – | `GET /media/{path}` | Static image files (not under `/api`). | – | image bytes | 004, 010 |

### 4.3 Key response shapes (field lists)

**Analysis**
`id`, `image_url`, `thumb_url`, `original_filename`, `width`, `height`, `face_count`, `model_name`, `threshold_used`, `inference_ms`, `created_at`, `faces[]`

**Face**
`id`, `bbox {x, y, w, h}` (original pixels), `det_score`, `person {id, name, category}` or `null`, `similarity` or `null`, `label_status` (`auto_matched`, `auto_unknown`, `manual_assigned`, `manual_unknown`)

**Person (summary)**
`id`, `name`, `category`, `reference_count`, `thumb_url`, `created_at`

**Person (detail)**
Summary fields + `notes`, `references[] {id, image_url, thumb_url, created_at}`

### 4.4 Behavior notes
- `POST /analyses` is atomic: either the analysis, faces and files all exist, or none do (NFR-010).
- `PUT .../label` with `person_id = null` and no `new_person` means "Mark as Unknown" and ignores `add_as_reference` (Q-05). With a Person and `add_as_reference = true`, the face crop and its stored embedding become a new reference, and the gallery index is invalidated.
- Changing the threshold affects only future analyses (E-12).
- Deleting a Person sets `faces.person_id` to null; the UI shows "Unknown" (E-11).

---

## 5. Data Model

### 5.1 ER diagram

```mermaid
erDiagram
    PERSONS ||--o{ REFERENCE_IMAGES : has
    PERSONS ||--o{ FACES : "labeled as (nullable)"
    ANALYSES ||--o{ FACES : contains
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
```

### 5.2 Table details

**`persons`**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NOT NULL, UNIQUE, case-insensitive (`COLLATE NOCASE`) |
| category | TEXT | NOT NULL, CHECK in (`artist`, `football_player`, `other`) |
| notes | TEXT | NULL |
| created_at, updated_at | DATETIME | NOT NULL |

**`reference_images`**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| person_id | INTEGER | NOT NULL, FK → persons.id, **ON DELETE CASCADE**, indexed |
| file_path | TEXT | NOT NULL (relative to `storage/`) |
| thumb_path | TEXT | NOT NULL |
| embedding | BLOB | NOT NULL — 512 × float32, L2-normalized (2,048 bytes) |
| det_score | REAL | NOT NULL |
| model_name | TEXT | NOT NULL |
| created_at | DATETIME | NOT NULL |

**`analyses`**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| image_path, thumb_path | TEXT | NOT NULL |
| original_filename | TEXT | NOT NULL (display only; never used as a path) |
| width, height | INTEGER | NOT NULL |
| face_count | INTEGER | NOT NULL, ≥ 0 |
| model_name | TEXT | NOT NULL |
| threshold_used | REAL | NOT NULL, 0–1 |
| inference_ms | INTEGER | NOT NULL |
| created_at | DATETIME | NOT NULL, indexed (descending list) |

**`faces`**
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| analysis_id | INTEGER | NOT NULL, FK → analyses.id, **ON DELETE CASCADE**, indexed |
| idx | INTEGER | NOT NULL — order within the image |
| bbox_x, bbox_y, bbox_w, bbox_h | INTEGER | NOT NULL — original-image pixels |
| det_score | REAL | NOT NULL |
| embedding | BLOB | NOT NULL — kept so "assign as reference" needs no re-inference |
| person_id | INTEGER | NULL, FK → persons.id, **ON DELETE SET NULL**, indexed |
| similarity | REAL | NULL — best score found, even if below threshold |
| label_status | TEXT | NOT NULL, CHECK in (`auto_matched`, `auto_unknown`, `manual_assigned`, `manual_unknown`) |
| created_at | DATETIME | NOT NULL |

**`settings`**
| Key | Default | Rule |
|---|---|---|
| `match_threshold` | 0.45 (provisional, tune via evaluation) | 0.00–1.00 |
| `max_upload_mb` | 10 | read-only in MVP |
| `max_faces` | 50 | read-only in MVP |

### 5.3 File storage layout
Relative to the `backend/` folder (the run directory; `VISAGE_STORAGE_DIR` also resolves there):
```
backend/storage/
  visage.db
  uploads/{uuid}.jpg            # analysis image (re-encoded, EXIF applied)
  thumbs/a_{uuid}.jpg           # analysis thumbnail (≈ 320 px)
  thumbs/r_{uuid}.jpg           # reference thumbnail
  references/{person_id}/{uuid}.jpg
```
Deleting a DB row triggers deletion of its files; `cleanup_orphans.py` finds any leftovers.

### 5.4 Integrity rules
- Foreign keys enforced (`PRAGMA foreign_keys=ON`).
- Embeddings must have the expected dimension and the same `model_name` as the running engine; the gallery index ignores or flags rows from a different model.
- Person delete → references cascade; faces keep their rows with `person_id = NULL`.

---

## 6. Implementation Sequence (summary)

The detailed checklist is in **`task.md`**. Order is chosen to de-risk the model first, then build the backend bottom-up, then the UI.

| Phase | Goal | Exit criterion |
|---|---|---|
| 0 | Repo, tooling, environment | Backend and frontend both start and respond. |
| 1 | **Face engine spike** (risk first) | A script detects faces and compares two photos on your machine within the time budget. |
| 2 | Backend foundation: config, DB, models, errors, health | `/health` reports model ready; tables created. |
| 3 | Gallery API: persons + references | FR-008 … FR-012 work via API tests. |
| 4 | Analysis API: upload, detect, match, save | FR-001 … FR-007, FR-015 … FR-017 work via API tests. |
| 5 | Tagging, correction, settings API | FR-013, FR-014, FR-018 work via API tests. |
| 6 | Frontend foundation: routing, API client, stores, layout | Pages render and call the API. |
| 7 | UI: Persons and references | US-005 … US-008 pass manually. |
| 8 | UI: Analyze, overlay, assign/correct | US-001 … US-004, US-009, US-010 pass manually. |
| 9 | UI: History and Settings | US-011 … US-013 pass manually. |
| 10 | Evaluation, hardening, documentation | Metrics report done; NFR checks done; README complete. |

---

## 7. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| `insightface` fails to install (C++ build tools on Windows) | Blocks project | Phase 1 spike; fallback engine behind `FaceEngine` (dlib `face_recognition` or `facenet-pytorch`). |
| First run downloads a large model (~hundreds of MB) | Slow or offline setup | Document in README; load at startup; health reports readiness. |
| Slow inference on large images | Misses NFR-001 | Resize before detection (AD-07); measure in Phase 1 and Phase 10. |
| Accuracy drops for look-alikes, masks, profiles | Wrong labels | Threshold tuning; correction UI; document limits (E-03, E-13). |
| Multiple Uvicorn workers break the in-memory gallery cache | Stale matches | Run a single worker; document it. |
| Test images are copyrighted or personal | Legal / ethical issue | Use licensed or self-made photos; record sources in `eval/README.md`; keep unlicensed data out of Git. |
