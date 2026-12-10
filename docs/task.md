# Visage — Implementation Tasks (MVP)

Based on `requirements.md` v0.1 and `architecture.md` v0.1. Work top to bottom; do not start a phase before the previous exit criterion is met.
Tags in brackets trace each task to requirements.

**Legend:** `[ ]` to do · `[x]` done · **Done when** = how you verify the task.

---

## Phase 0 — Project setup
- [x] **T-001** Create the repo with the folder layout from `architecture.md` §3 and a `.gitignore` (storage, `.env`, `node_modules`, venv, model files).
  Done when: structure exists and first commit is made.
  Done (2026-12-09): structure + `.gitignore` + first commit `1cb31ab`.
- [x] **T-002** Create the Python 3.11+ virtual environment and a `requirements.txt` with the backend libraries (FastAPI, Uvicorn, SQLAlchemy, Pydantic v2, pydantic-settings, Pillow, NumPy, onnxruntime, insightface, python-multipart, pytest, httpx, Ruff).
  Done when: install succeeds on your machine.
  Done (2026-12-09): all 13 libraries installed into `.venv` (CPython 3.12.13); insightface 0.7.3 wheel built from source; `pip check` clean; all imports verified.
- [x] **T-003** Scaffold the Vue 3 + TypeScript app with Vite, Vue Router, Pinia, ESLint, Prettier, Vitest.
  Done when: dev server shows the default page.
  Done (2026-12-09): Vite 8.4.2 scaffold with Vue 3.5, TS 6, vue-router 5, Pinia 4, ESLint 10, Prettier 3.10, Vitest 5.1; `npm run build`, `npm run lint`, `npm test` pass; dev server serves the default page at :5173.
- [x] **T-004** Add `.env.example` (DB path, storage dir, max upload MB, max faces, model name, CORS origin).
  Done when: all settings are listed and documented.
  Done (2026-12-09): `backend/.env.example` with `VISAGE_DB_PATH`, `VISAGE_STORAGE_DIR`, `VISAGE_MAX_UPLOAD_MB`, `VISAGE_MAX_FACES`, `VISAGE_MODEL_NAME`, `VISAGE_CORS_ORIGIN`; each documented with defaults. `.env` stays ignored.
- [x] **T-005** Write the first README section: prerequisites, run commands, ethics notice draft (NFR-005, NFR-008).
  Done when: a fresh clone can follow it to start both servers (finish in Phase 10).
  Done (2026-12-09): `README.md` v0.1 — prerequisites (Python 3.11+, Node 20+, Windows C++ build tools), 5-step setup/run (both servers), `.env` copy, ethics notice draft, first-run model-download note. Fresh-clone check deferred to Phase 10 (backend app not implemented yet).

## Phase 1 — Face engine spike (de-risk first)
- [x] **T-006** Run a standalone experiment: load the model, detect faces in 3 sample photos, print boxes and embedding size. [NFR-009]
  Done when: faces found and embeddings have the expected dimension (512).
  Done (2026-12-09): `backend/scripts/spike_t006.py`; `buffalo_l` downloaded/loaded on CPU. `t1.jpg` (1280×886) → 6 faces, det_score 0.87–0.92, all embeddings 512-d. Bundled masked/tight-crop images returned 0 faces (expected).
- [x] **T-007** Compare two photos of the same person and two of different people; record cosine similarities. [Q-03]
  Done when: same-person scores are clearly higher than different-person scores; note a first threshold guess.
  Done (2026-12-09): 3 Commons portraits (Obama 2009 + 2012, Biden 2021). Same person 0.7624; different −0.0709 / −0.0244. Provisional threshold 0.45 sits between; recorded in `eval/results/t007_similarities.txt`, sources/licenses in `eval/README.md`.
- [x] **T-008** Measure time per image at 1–12 MP with 1, 5, 20 faces; test the ≤ 1600 px resize idea. [NFR-001, AD-07]
  Done when: timings are recorded and meet ≤ 10 s; otherwise adjust the resize size.
  Done (2026-12-09): with the chosen `buffalo_s`, every combination of 1/4/8/12 MP × 1/5/20 faces runs in ≤ 1.2 s on the AD-07 ≤1600 px copy. `buffalo_l` baseline (12–15 s for 20 faces) kept in `eval/results/t008_timings_buffalo_l.txt`.
- [x] **T-009** If install or speed fails, try the fallback model and decide. [Risk table]
  Done when: one engine is chosen and noted in `architecture.md`.
  Done (2026-12-09): chose InsightFace `buffalo_s` (SCRFD-500M + MobileFaceNet 512-d): 20 faces 1.4 s vs 14.7 s for `buffalo_l`; same/different separation 0.7097 vs ≤ 0.038. Noted in `architecture.md` AD-01 (and AD-13); `VISAGE_MODEL_NAME` updated. Comparison: `eval/results/t009_model_comparison.txt`.

**Phase 1 review (2026-12-10): PASS.** Spikes and results committed; NFR-001 met (≤1.2 s worst case on the ≤1600 px copy); AD-01/AD-13 documented; threshold 0.45 still provisional (T-060/T-061).

## Phase 2 — Backend foundation
- [x] **T-010** Implement `core/config.py` loading `.env`. 
  Done when: values are read in a small test.
  Done (2026-12-10): `backend/app/core/config.py` — pydantic-settings `Settings`, `VISAGE_` prefix, `backend/.env`, defaults matching `.env.example`; 3 tests in `tests/unit/test_config.py` pass.
- [x] **T-011** Implement logging with request duration. [NFR-012]
  Done when: each request logs method, path, status, ms.
  Done (2026-12-10): `backend/app/core/logging.py` — `setup_logging()` (root stream handler) and pure-ASGI `RequestLoggingMiddleware` logging `METHOD PATH -> status ms`; failures log `-> 500 ms` with traceback. 2 tests in `tests/unit/test_logging.py` pass; wire `setup_logging()` + middleware in `main.py` (T-018).
- [x] **T-012** Implement the error classes and global handlers with the common error shape and codes. 
  Done when: a test raises each error and sees the correct HTTP status and code.
  Done (2026-12-10): `backend/app/core/errors.py` — `ApiError` base + 10 subclasses covering every documented code (400–503), `error_payload()` shape `{error:{code,message,details?}}`, handlers for domain errors, request validation, `HTTPException` and unhandled exceptions, plus `register_exception_handlers()` (to wire in `main.py`, T-018). 15 tests in `tests/unit/test_errors.py` pass; ruff clean.
- [x] **T-013** Implement DB session, SQLite pragmas (foreign keys, WAL), and `init_db`. [AD-11]
  Done when: pragmas confirmed by a test.
  Done (2026-12-10): `backend/app/db/` — `base.py` (`Base`), `session.py` (`make_engine()` with `foreign_keys=ON` + `journal_mode=WAL`, relative paths resolved against `backend/`, `SessionLocal`, `get_db`, single-worker friendly), `init_db.py` (`create_all`; seeding is T-015). 3 tests in `tests/unit/test_db.py` pass; ruff clean.
- [x] **T-014** Implement the five SQLAlchemy models with constraints, indexes, and cascade rules from `architecture.md` §5. 
  Done when: tables are created; deleting a person cascades to references and nulls `faces.person_id` (test).
  Done (2026-12-10): `backend/app/models/` — `Person` (NOCASE unique name, category CHECK), `ReferenceImage`, `Analysis` (checks + created_at index), `Face` (label_status CHECK, FK cascades), `Setting` (key/value); `models/__init__.py` registers all tables for `create_all`. 6 tests in `tests/unit/test_models.py` pass (tables, person/analysis cascades, case-insensitive unique, CHECKs); ruff clean.
- [x] **T-015** Seed default settings (`match_threshold`, `max_upload_mb`, `max_faces`). 
  Done when: values exist after first start.
  Done (2026-12-10): `init_db()` now seeds the three `settings` rows (`match_threshold` 0.45, upload limits from `VISAGE_*` config); insert-only, existing values are never overwritten. 2 tests in `tests/unit/test_init_db.py` pass; ruff clean.
- [x] **T-016** Implement `utils/image_utils.py`: decode, verify, EXIF rotation, RGB conversion, pixel-limit check, resize with scale factor, crop, thumbnail. [E-08, E-09, E-10]
  Done when: unit tests pass for rotated, grayscale, corrupted, and oversized images.
  Done (2026-12-10): `backend/app/utils/image_utils.py` — `decode_image()` (verify + JPEG/PNG format check + 50 MP pixel limit + EXIF transpose + RGB), `resize_for_detection()` (≤1600 px, returns scale), `crop_image()`, `make_thumbnail()` (≤320 px); raises `UnsupportedMediaError`/`ImageTooLargePixelsError`. 11 tests in `tests/unit/test_image_utils.py` pass; ruff clean.
- [x] **T-017** Implement `StorageService` (save with UUID names, delete, URL building, cleanup on failure). [NFR-004, NFR-006, NFR-010]
  Done when: unit tests show files are created and removed.
  Done (2026-12-10): `backend/app/services/storage_service.py` — `StorageService` with `save_analysis_image/thumbnail`, `save_reference_image/thumbnail` (UUID names, re-encoded JPEG, layout §5.3), `delete`/`delete_many` (idempotent, NFR-010), `url_for` (`/media/...`), path-traversal guard (NFR-006). 9 tests in `tests/unit/test_storage_service.py` pass; ruff clean.
- [x] **T-018** Implement the `FaceEngine` interface and `InsightFaceEngine`; load once in app lifespan; expose readiness. [NFR-009, E-16]
  Done when: `GET /health` shows `model_ready: true` after startup.
  Done (2026-12-10): `backend/app/services/face_engine.py` (`FaceEngine` ABC, `DetectedFace`, `InsightFaceEngine` with detection on the ≤1600 px copy and boxes mapped to original pixels); `app/main.py` `create_app(engine_factory=None)` + lifespan (init_db, load once, failure → not ready, E-16); `api/v1/health.py` → `GET /api/v1/health`. 2 tests in `tests/api/test_health.py` pass; real `buffalo_s` smoke run returned `model_ready: true`. ruff clean.
- [x] **T-019** Mount CORS (frontend origin only) and the `/media` static route. [NFR-006, AD-12]
  Done when: browser can load an image from `/media`.
  Done (2026-12-10): `create_app()` now mounts `/media` (`StaticFiles` over the storage root, layout §5.3) and `CORSMiddleware` with `allow_origins=[VISAGE_CORS_ORIGIN]` only. 4 tests in `tests/api/test_static_and_cors.py` pass (file served, origin allowed, others rejected, preflight); ruff clean.
- [x] **T-020** Build a **fake FaceEngine** for tests (deterministic boxes and embeddings). 
  Done when: API tests can run without the real model.
  Done (2026-12-10): `backend/tests/fake_engine.py` — `FakeFaceEngine` (`FaceEngine` subclass, preset faces or one centered face, 512-d one-hot embeddings) + `one_hot_embedding()`; used by the API tests (`tests/api/test_health.py`, `test_static_and_cors.py`). 3 tests in `tests/unit/test_fake_engine.py` pass; ruff clean.

**Phase 2 exit:** `/health` OK, tables created, tests green. Verified (60 tests pass, real-model smoke OK).

**Phase 2 review (2026-12-10): PASS.** Tests/ruff green; real `buffalo_s` startup OK; errors/DB/models align with §4–§5. Open: NFR-012 inference-time logging (Phase 4), httpx/starlette testclient deprecation (Phase 10), Q-01..Q-09. Storage tree in `architecture.md` aligned to the backend-relative contract.

## Phase 3 — Gallery API (persons and references)
- [ ] **T-021** Implement `GalleryIndex` (build matrix from DB, `invalidate`, `match` with max-per-person, threshold, greedy one-to-one). [FR-005, Q-01, E-04, AD-08]
  Done when: unit tests cover: empty gallery, one match, below threshold, two faces competing for one person.
- [ ] **T-022** `POST /persons` with unique case-insensitive name. [FR-008, E-05]
  Done when: duplicate returns 409 `DUPLICATE_NAME`.
- [ ] **T-023** `GET /persons` (search, category filter, pagination) and `GET /persons/{id}`. [FR-010]
  Done when: list shows reference count and thumbnail.
- [ ] **T-024** `PATCH /persons/{id}`. [FR-011]
  Done when: rename to an existing name returns 409; invalid category returns 422.
- [ ] **T-025** `POST /persons/{id}/references` — batch upload, require exactly one face, save embedding, per-file accepted/rejected results, invalidate gallery. [FR-009, Q-04, E-06]
  Done when: 0-face and 2-face files are rejected with `NO_FACE` / `MULTIPLE_FACES` while valid ones in the same batch are saved.
- [ ] **T-026** `DELETE /persons/{id}/references/{ref_id}` and `DELETE /persons/{id}` with file cleanup and index invalidation. [FR-012, NFR-004]
  Done when: DB rows and files are gone; matching no longer uses them.
- [ ] **T-027** API tests for all of the above using the fake engine.
  Done when: tests green.

**Phase 3 exit:** FR-008 … FR-012 verified through API tests.

## Phase 4 — Analysis API
- [ ] **T-028** Upload validation: type by decoding, size limit, pixel limit. [FR-002, E-10]
  Done when: wrong type → 415, too large → 413, corrupt → 422/415 with the right code.
- [ ] **T-029** `AnalysisService.analyze`: decode → resize copy → detect/embed → map boxes back → cap at 50 faces → match → save in one transaction with model name and threshold. [FR-001, FR-003, FR-005, E-02, NFR-011, AD-06, AD-07]
  Done when: `POST /analyses` returns a full Analysis for a multi-face test image.
- [ ] **T-030** Create analysis thumbnail and store the re-encoded image. 
  Done when: both URLs load from `/media`.
- [ ] **T-031** Zero-face and empty-gallery cases return correct data for the UI messages. [FR-007, E-01]
  Done when: tests check `face_count = 0` and all-Unknown results.
- [ ] **T-032** Failure handling: simulate an engine/DB/disk error and confirm rollback and file cleanup. [NFR-010, E-17]
  Done when: no orphan rows or files remain after a forced failure.
- [ ] **T-033** `GET /analyses` (paged, newest first), `GET /analyses/{id}`. [FR-015, FR-016]
  Done when: order and pagination tests pass.
- [ ] **T-034** `DELETE /analyses/{id}` removing rows and files. [FR-017]
  Done when: files are gone from disk (test).
- [ ] **T-035** Log inference time for each analysis and store `inference_ms`. [NFR-012]
  Done when: value present in response and log.

**Phase 4 exit:** FR-001 … FR-007, FR-015 … FR-017 verified; first end-to-end run with the **real model** on sample photos.

## Phase 5 — Tagging, correction, settings API
- [ ] **T-036** `PUT /analyses/{id}/faces/{face_id}/label`: assign to existing Person, create new Person, or mark Unknown; set `label_status`. [FR-013, FR-014, Q-05]
  Done when: all three paths work and persist.
- [ ] **T-037** "Add as reference": crop the face, save file and thumbnail, copy stored embedding as a new reference, invalidate gallery. [FR-013]
  Done when: reference count +1; a new photo of that person is recognized afterwards (real-model check).
- [ ] **T-038** `GET /settings`, `PUT /settings` with 0–1 validation; applies to new analyses only. [FR-018, E-12]
  Done when: 1.5 → 422; old analyses keep their `threshold_used`.
- [ ] **T-039** API tests for T-036 … T-038.
  Done when: tests green.

**Phase 5 exit:** FR-013, FR-014, FR-018 verified. **Backend MVP complete.**

## Phase 6 — Frontend foundation
- [ ] **T-040** Configure the Vite dev proxy for `/api` and `/media`; create the HTTP client with error-code mapping.
  Done when: the Settings call from the browser returns data.
- [ ] **T-041** Define TypeScript types for Person, Analysis, Face, Settings, Error.
  Done when: API modules compile with no `any`.
- [ ] **T-042** Create the router, app layout (nav: Analyze, People, History, Settings), and the Pinia stores.
  Done when: all routes render a placeholder.
- [ ] **T-043** Shared components: `ConfirmDialog`, `ToastHost`, loading and empty-state components.
  Done when: used by at least one page.
- [ ] **T-044** Add the ethics notice in the footer or Settings page. [NFR-005]
  Done when: notice visible on every page or on Settings.

## Phase 7 — UI: People and references
- [ ] **T-045** `PersonsView` list with search and category filter. [FR-010]
  Done when: shows thumbnail, name, category, photo count.
- [ ] **T-046** `PersonForm` (create/edit) with validation and duplicate-name message. [FR-008, FR-011, US-005, US-007]
  Done when: duplicate shows "Name already exists".
- [ ] **T-047** `PersonDetailView` with reference grid. [FR-010]
  Done when: references show as thumbnails.
- [ ] **T-048** `ReferenceUploader` with multi-file selection and per-file result list (accepted / rejected + reason). [FR-009, US-006]
  Done when: mixed batch shows both outcomes.
- [ ] **T-049** Delete reference and delete person with confirmation. [FR-012, US-008]
  Done when: cancel does nothing; confirm removes and refreshes the list.

**Phase 7 exit:** US-005 … US-008 pass manually.

## Phase 8 — UI: Analyze, overlay, tagging
- [ ] **T-050** `ImageUploader` with drag-drop, client-side type/size check, loading indicator. [FR-001, FR-002, US-001]
  Done when: bad files show messages before or after upload.
- [ ] **T-051** `FaceOverlay` drawing boxes and labels scaled to the displayed image; handles window resize. [FR-004, NFR-007, AD-06, US-002]
  Done when: boxes stay aligned at several widths.
- [ ] **T-052** `FaceList` with label, score, hover/click sync with boxes; distinct style for Unknown. [FR-006, US-003]
  Done when: hovering a list row highlights the box.
- [ ] **T-053** Empty states: "No faces detected" and "Add people to your gallery". [FR-007, US-004]
  Done when: both appear in the right situations.
- [ ] **T-054** `AssignFaceDialog`: pick existing Person (searchable), create new Person, "Add as reference" checkbox (default on), "Mark as Unknown". [FR-013, FR-014, US-009, US-010]
  Done when: label updates immediately and stays after reload.
- [ ] **T-055** Show notice when faces were skipped due to the 50-face cap. [E-02]
  Done when: message visible in an over-limit test.

**Phase 8 exit:** US-001 … US-004, US-009, US-010 pass manually.

## Phase 9 — UI: History and Settings
- [ ] **T-056** `HistoryView` with paged list (thumbnail, date, face count). [FR-015, US-011]
  Done when: newest first.
- [ ] **T-057** `AnalysisDetailView` reusing overlay and list; delete with confirmation. [FR-016, FR-017, US-011, US-012]
  Done when: reopened analysis looks identical to the original result.
- [ ] **T-058** `SettingsView` with threshold slider/number input, validation, and explanation of the trade-off. [FR-018, US-013]
  Done when: invalid value is rejected; valid value persists.

**Phase 9 exit:** US-011 … US-013 pass manually. **Frontend MVP complete.**

## Phase 10 — Evaluation, hardening, documentation
- [ ] **T-059** Build the evaluation set in `eval/`: enrolled people (3–5 reference photos each), test photos with known identities (frontal, side, glasses, group photos), plus photos of people **not** enrolled. Record sources and licenses in `eval/README.md`. [NFR-002, NFR-005]
  Done when: ground-truth file lists the identity of every test face.
- [ ] **T-060** Write `scripts/evaluate.py` to compute detection recall, rank-1 accuracy, false-accept and false-reject rates, and a threshold sweep. [NFR-002]
  Done when: results saved in `eval/results/`.
- [ ] **T-061** Choose the default threshold from the sweep and update the seed value. [Q-03]
  Done when: chosen value and the reason are documented.
- [ ] **T-062** Performance check on 1, 5, 20-face images. [NFR-001]
  Done when: all ≤ 10 s, or results and mitigation recorded.
- [ ] **T-063** Security and robustness pass: oversized pixels, wrong extensions, path names, CORS, concurrent uploads. [NFR-006, E-15]
  Done when: manual checklist is ticked.
- [ ] **T-064** Run `cleanup_orphans.py` after the failure tests to confirm no orphans. [NFR-010]
  Done when: reports zero orphans.
- [ ] **T-065** Browser check on Chrome, Edge, Firefox at ≥ 1024 px. [NFR-007]
  Done when: all stories pass in each browser.
- [ ] **T-066** Run through every acceptance criterion in `requirements.md` §4 and record pass/fail.
  Done when: all **Must** criteria pass.
- [ ] **T-067** Finish the README: setup in ≤ 5 commands, model download note, single-worker note, limitations (E-03, E-13, E-14), ethics notice. [NFR-005, NFR-008]
  Done when: a clean machine follows it successfully.
- [ ] **T-068** Prepare a demo script and screenshots for the study report.
  Done when: demo runs end to end without errors.

**Phase 10 exit = MVP Definition of Done** (`requirements.md` §6.3).

---

## Requirement coverage check

| Requirement | Tasks |
|---|---|
| FR-001, FR-002 | T-028, T-029, T-050 |
| FR-003, FR-004 | T-029, T-051 |
| FR-005, FR-006 | T-021, T-029, T-052 |
| FR-007 | T-031, T-053 |
| FR-008 | T-022, T-046 |
| FR-009 | T-025, T-048 |
| FR-010 | T-023, T-045, T-047 |
| FR-011 | T-024, T-046 |
| FR-012 | T-026, T-049 |
| FR-013 | T-036, T-037, T-054 |
| FR-014 | T-036, T-054 |
| FR-015, FR-016 | T-033, T-056, T-057 |
| FR-017 | T-034, T-057 |
| FR-018 | T-038, T-058 |
| NFR-001 | T-008, T-062 |
| NFR-002 | T-059, T-060, T-061 |
| NFR-004 | T-017, T-026, T-034 |
| NFR-005 | T-005, T-044, T-067 |
| NFR-006 | T-016, T-019, T-063 |
| NFR-007 | T-051, T-065 |
| NFR-008 | T-005, T-067 |
| NFR-009 | T-018, T-020 |
| NFR-010 | T-017, T-032, T-064 |
| NFR-011, NFR-012 | T-011, T-029, T-035 |
