# Visage — ໜ້າວຽກການຈັດຕັ້ງປະຕິບັດ (MVP)

ອີງໃສ່ `requirements.md` v0.1 ແລະ `architecture.md` v0.1. ເຮັດຈາກເທິງລົງລຸ່ມ; ຢ່າເລີ່ມໄລຍະໃໝ່ກ່ອນທີ່ເງື່ອນໄຂສິ້ນສຸດຂອງໄລຍະກ່ອນຈະບັນລຸ.
ແທັກໃນວົງເລັບສະແດງການເຊື່ອມໂຍງແຕ່ລະໜ້າວຽກກັບຂໍ້ກຳນົດ.

**ຄຳອະທິບາຍ:** `[ ]` ຕ້ອງເຮັດ · `[x]` ແລ້ວ · **ສຳເລັດເມື່ອ** = ວິທີກວດສອບໜ້າວຽກ.

---

## ໄລຍະທີ 0 — ການຕິດຕັ້ງໂຄງການ
- [x] **T-001** ສ້າງ repo ດ້ວຍໂຄງສ້າງໂຟນເດີຈາກ `architecture.md` §3 ແລະ `.gitignore` (storage, `.env`, `node_modules`, venv, ໄຟລ໌ໂມເດລ).
  ສຳເລັດເມື່ອ: ມີໂຄງສ້າງ ແລະ ມີ commit ທຳອິດ.
  ສຳເລັດ (2026-12-09): ໂຄງສ້າງ + `.gitignore` + commit ທຳອິດ `1cb31ab`.
- [x] **T-002** ສ້າງ virtual environment ຂອງ Python 3.11+ ແລະ `requirements.txt` ທີ່ມີໄລບຣາລີຝັ່ງ backend (FastAPI, Uvicorn, SQLAlchemy, Pydantic v2, pydantic-settings, Pillow, NumPy, onnxruntime, insightface, python-multipart, pytest, httpx, Ruff).
  ສຳເລັດເມື່ອ: ການຕິດຕັ້ງສຳເລັດເທິງເຄື່ອງຂອງທ່ານ.
  ສຳເລັດ (2026-12-09): ຕິດຕັ້ງທັງ 13 ໄລບຣາລີໃນ `.venv` (CPython 3.12.13); ສ້າງ wheel insightface 0.7.3 ຈາກ source; `pip check` ຜ່ານ; ກວດ import ທັງໝົດແລ້ວ.
- [x] **T-003** ສ້າງໂຄງແອັບ Vue 3 + TypeScript ດ້ວຍ Vite, Vue Router, Pinia, ESLint, Prettier, Vitest.
  ສຳເລັດເມື່ອ: dev server ສະແດງໜ້າເລີ່ມຕົ້ນ.
  ສຳເລັດ (2026-12-09): scaffold Vite 8.4.2 ດ້ວຍ Vue 3.5, TS 6, vue-router 5, Pinia 4, ESLint 10, Prettier 3.10, Vitest 5.1; `npm run build`, `npm run lint`, `npm test` ຜ່ານ; dev server ໃຫ້ບໍລິການໜ້າເລີ່ມຕົ້ນທີ່ :5173.
- [x] **T-004** ເພີ່ມ `.env.example` (ເສັ້ນທາງ DB, storage dir, ຂະໜາດອັບໂຫຼດສູງສຸດເປັນ MB, ຈຳນວນໜ້າສູງສຸດ, ຊື່ໂມເດລ, CORS origin).
  ສຳເລັດເມື່ອ: ທຸກການຕັ້ງຄ່າຖືກລາຍຊື່ ແລະ ອະທິບາຍ.
  ສຳເລັດ (2026-12-09): `backend/.env.example` ມີ `VISAGE_DB_PATH`, `VISAGE_STORAGE_DIR`, `VISAGE_MAX_UPLOAD_MB`, `VISAGE_MAX_FACES`, `VISAGE_MODEL_NAME`, `VISAGE_CORS_ORIGIN`; ແຕ່ລະອັນອະທິບາຍພ້ອມຄ່າເລີ່ມຕົ້ນ. `.env` ຍັງຖືກລະເວັ້ນ.
- [x] **T-005** ຂຽນພາກ README ທຳອິດ: ຂໍ້ກຳນົດເບື້ອງຕົ້ນ, ຄຳສັ່ງລັນ, ຮ່າງປະກາດດ້ານຈັນຍາບັນ (NFR-005, NFR-008).
  ສຳເລັດເມື່ອ: clone ໃໝ່ສາມາດເຮັດຕາມເພື່ອເລີ່ມເຊີບເວີທັງສອງ (ສຳເລັດໃນໄລຍະທີ 10).
  ສຳເລັດ (2026-12-09): `README.md` v0.1 — ຂໍ້ກຳນົດເບື້ອງຕົ້ນ (Python 3.11+, Node 20+, Windows C++ build tools), ການຕິດຕັ້ງ/ລັນ 5 ຂັ້ນ (ເຊີບເວີທັງສອງ), ການຄັດລອກ `.env`, ຮ່າງປະກາດດ້ານຈັນຍາບັນ, ໝາຍເຫດການດາວໂຫຼດໂມເດລຄັ້ງທຳອິດ. ການກວດ clone ໃໝ່ເລື່ອນໄປໄລຍະທີ 10 (ແອັບ backend ຍັງບໍ່ໄດ້ຈັດຕັ້ງ).

## ໄລຍະທີ 1 — ການທົດລອງເຄື່ອງຈັກໜ້າ (ຫຼຸດຄວາມສ່ຽງກ່ອນ)
- [x] **T-006** ລັນການທົດລອງແຍກ: ໂຫຼດໂມເດລ, ກວດຈັບໜ້າໃນຮູບຕົວຢ່າງ 3 ຮູບ, ພິມກອບ ແລະ ຂະໜາດ embedding. [NFR-009]
  ສຳເລັດເມື່ອ: ພົບໜ້າ ແລະ embedding ມີຂະໜາດທີ່ຄາດວ່າ (512).
  ສຳເລັດ (2026-12-09): `backend/scripts/spike_t006.py`; ດາວໂຫຼດ/ໂຫຼດ `buffalo_l` ເທິງ CPU. `t1.jpg` (1280×886) → 6 ໜ້າ, det_score 0.87–0.92, embedding ທັງໝົດ 512-d. ຮູບທີ່ຕິດມາພ້ອມທີ່ປິດໜ້າ/ຕັດແໜ້ນໃຫ້ຜົນ 0 ໜ້າ (ຕາມຄາດ).
- [x] **T-007** ປຽບທຽບຮູບສອງຮູບຂອງຄົນດຽວກັນ ແລະ ສອງຮູບຂອງຄົນລະຄົນ; ບັນທຶກຄວາມຄ້າຍຄືງແບບໂຄຊິນ. [Q-03]
  ສຳເລັດເມື່ອ: ຄະແນນຄົນດຽວກັນສູງກວ່າຄະແນນຄົນລະຄົນຢ່າງຊັດເຈນ; ບັນທຶກການເດົາຂີດຈຳກັດຄັ້ງທຳອິດ.
  ສຳເລັດ (2026-12-09): 3 ຮູບຄົນຈາກ Commons (Obama 2009 + 2012, Biden 2021). ຄົນດຽວກັນ 0.7624; ຄົນລະຄົນ −0.0709 / −0.0244. ຂີດຈຳກັດຊົ່ວຄາວ 0.45 ຢູ່ລະຫວ່າງກາງ; ບັນທຶກໃນ `eval/results/t007_similarities.txt`, ແຫຼ່ງ/ອາະສິດໃນ `eval/README.md`.
- [x] **T-008** ວັດເວລາຕໍ່ຮູບທີ່ 1–12 MP ດ້ວຍ 1, 5, 20 ໜ້າ; ທົດສອບແນວຄິດການຫຍໍ້ຂະໜາດ ≤ 1600 px. [NFR-001, AD-07]
  ສຳເລັດເມື່ອ: ບັນທຶກເວລາແລ້ວ ແລະ ຕອບສະໜອງ ≤ 10 s; ຖ້າບໍ່ດັ່ງນັ້ນ ໃຫ້ປັບຂະໜາດຫຍໍ້.
  ສຳເລັດ (2026-12-09): ດ້ວຍ `buffalo_s` ທີ່ເລືອກ, ທຸກການປະສົມຂອງ 1/4/8/12 MP × 1/5/20 ໜ້າ ໃຊ້ເວລາ ≤ 1.2 s ເທິງສຳເນົາ ≤1600 px ຕາມ AD-07. ຄ່າພື້ນຖານ `buffalo_l` (12–15 s ສຳລັບ 20 ໜ້າ) ເກັບໄວ້ໃນ `eval/results/t008_timings_buffalo_l.txt`.
- [x] **T-009** ຖ້າການຕິດຕັ້ງ ຫຼື ຄວາມໄວລົ້ມເຫຼວ, ລອງໂມເດລສຳຮອງ ແລະ ຕັດສິນໃຈ. [Risk table]
  ສຳເລັດເມື່ອ: ເລືອກເຄື່ອງຈັກໜຶ່ງ ແລະ ບັນທຶກໃນ `architecture.md`.
  ສຳເລັດ (2026-12-09): ເລືອກ InsightFace `buffalo_s` (SCRFD-500M + MobileFaceNet 512-d): 20 ໜ້າ 1.4 s ທຽບກັບ 14.7 s ຂອງ `buffalo_l`; ການແຍກຄົນດຽວ/ຄົນລະຄົນ 0.7097 ທຽບກັບ ≤ 0.038. ບັນທຶກໃນ `architecture.md` AD-01 (ແລະ AD-13); ອັບເດດ `VISAGE_MODEL_NAME`. ການປຽບທຽບ: `eval/results/t009_model_comparison.txt`.

**ການທົບທວນໄລຍະທີ 1 (2026-12-10): PASS.** ການ spike ແລະ ຜົນຖືກ commit; NFR-001 ບັນລຸ (ກໍລະນີແຍ່ທີ່ສຸດ ≤1.2 s ເທິງສຳເນົາ ≤1600 px); AD-01/AD-13 ບັນທຶກ; ຂີດຈຳກັດ 0.45 ຍັງເປັນຊົ່ວຄາວ (T-060/T-061).

## ໄລຍະທີ 2 — ພື້ນຖານ backend
- [x] **T-010** ຈັດຕັ້ງ `core/config.py` ເພື່ອໂຫຼດ `.env`.
  ສຳເລັດເມື່ອ: ຄ່າຖືກອ່ານໃນການທົດສອບນ້ອຍ.
  ສຳເລັດ (2026-12-10): `backend/app/core/config.py` — pydantic-settings `Settings`, prefix `VISAGE_`, `backend/.env`, ຄ່າເລີ່ມຕົ້ນກົງກັບ `.env.example`; 3 ການທົດສອບໃນ `tests/unit/test_config.py` ຜ່ານ.
- [x] **T-011** ຈັດຕັ້ງການ log ພ້ອມໄລຍະເວລາຂອງ request. [NFR-012]
  ສຳເລັດເມື່ອ: ແຕ່ລະ request log method, path, status, ms.
  ສຳເລັດ (2026-12-10): `backend/app/core/logging.py` — `setup_logging()` (root stream handler) ແລະ `RequestLoggingMiddleware` ແບບ ASGI ລ້ວນ logging `METHOD PATH -> status ms`; ຄວາມລົ້ມເຫຼວ log `-> 500 ms` ພ້ອມ traceback. 2 ການທົດສອບໃນ `tests/unit/test_logging.py` ຜ່ານ; ເຊື່ອມ `setup_logging()` + middleware ໃນ `main.py` (T-018).
- [x] **T-012** ຈັດຕັ້ງຄລາສຂໍ້ຜິດພາດ ແລະ handler ທົ່ວໂລກດ້ວຍຮູບແບບ ແລະ ລະຫັດຂໍ້ຜິດພາດຮ່ວມ.
  ສຳເລັດເມື່ອ: ການທົດສອບເຮັດໃຫ້ເກີດແຕ່ລະຂໍ້ຜິດພາດ ແລະ ເຫັນ HTTP status ແລະ ລະຫັດທີ່ຖືກຕ້ອງ.
  ສຳເລັດ (2026-12-10): `backend/app/core/errors.py` — ຖານ `ApiError` + 10 ຄລາສຍ່ອຍກວມທຸກລະຫັດທີ່ບັນທຶກ (400–503), ຮູບແບບ `error_payload()` ເປັນ `{error:{code,message,details?}}`, handler ສຳລັບຂໍ້ຜິດພາດໂດເມນ, ການກວດສອບ request, `HTTPException` ແລະ ຂໍ້ຜິດພາດທີ່ບໍ່ໄດ້ຈັດການ, ພ້ອມ `register_exception_handlers()` (ເຊື່ອມໃນ `main.py`, T-018). 15 ການທົດສອບໃນ `tests/unit/test_errors.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-013** ຈັດຕັ້ງ DB session, pragma ຂອງ SQLite (foreign keys, WAL) ແລະ `init_db`. [AD-11]
  ສຳເລັດເມື່ອ: pragma ຖືກຢືນຢັນດ້ວຍການທົດສອບ.
  ສຳເລັດ (2026-12-10): `backend/app/db/` — `base.py` (`Base`), `session.py` (`make_engine()` ດ້ວຍ `foreign_keys=ON` + `journal_mode=WAL`, ເສັ້ນທາງສຳພັນຖືກແກ້ທຽບກັບ `backend/`, `SessionLocal`, `get_db`, ເໝາະກັບ worker ດຽວ), `init_db.py` (`create_all`; ການໃສ່ຄ່າເລີ່ມຕົ້ນແມ່ນ T-015). 3 ການທົດສອບໃນ `tests/unit/test_db.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-014** ຈັດຕັ້ງຫ້າໂມເດລ SQLAlchemy ພ້ອມຂໍ້ຈຳກັດ, index ແລະກົດ cascade ຈາກ `architecture.md` §5.
  ສຳເລັດເມື່ອ: ຕາຕະລາງຖືກສ້າງ; ການລຶບບຸກຄົນ cascade ໄປຫາຮູບອ້າງອິງ ແລະ ຕັ້ງ `faces.person_id` ເປັນ null (ການທົດສອບ).
  ສຳເລັດ (2026-12-10): `backend/app/models/` — `Person` (ຊື່ NOCASE ບໍ່ຊ້ຳ, category CHECK), `ReferenceImage`, `Analysis` (check + index created_at), `Face` (label_status CHECK, FK cascade), `Setting` (key/value); `models/__init__.py` ລົງທະບຽນທຸກຕາຕະລາງສຳລັບ `create_all`. 6 ການທົດສອບໃນ `tests/unit/test_models.py` ຜ່ານ (ຕາຕະລາງ, cascade ບຸກຄົນ/ການວິເຄາະ, ຊື່ບໍ່ຊ້ຳແບບບໍ່ສົນໂຕພິມ, CHECK); ruff ສະອາດ.
- [x] **T-015** ໃສ່ຄ່າເລີ່ມຕົ້ນການຕັ້ງຄ່າ (`match_threshold`, `max_upload_mb`, `max_faces`).
  ສຳເລັດເມື່ອ: ຄ່າມີຢູ່ຫຼັງການເລີ່ມຄັ້ງທຳອິດ.
  ສຳເລັດ (2026-12-10): `init_db()` ຕອນນີ້ໃສ່ສາມແຖວ `settings` (`match_threshold` 0.45, ຂີດຈຳກັດການອັບໂຫຼດຈາກ config `VISAGE_*`); ໃສ່ສະເພາະເມື່ອຍັງບໍ່ມີ, ຄ່າທີ່ມີຢູ່ບໍ່ເຄີຍຖືກຂຽນທັບ. 2 ການທົດສອບໃນ `tests/unit/test_init_db.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-016** ຈັດຕັ້ງ `utils/image_utils.py`: decode, verify, ໝຸນຕາມ EXIF, ແປງເປັນ RGB, ກວດຂີດຈຳກັດ pixel, ຫຍໍ້ພ້ອມ scale factor, crop, thumbnail. [E-08, E-09, E-10]
  ສຳເລັດເມື່ອ: ການທົດສອບຫົວໜ່ວຍຜ່ານສຳລັບຮູບທີ່ໝຸນ, ສີເທົາ, ເສຍຫາຍ ແລະ ໃຫຍ່ເກີນ.
  ສຳເລັດ (2026-12-10): `backend/app/utils/image_utils.py` — `decode_image()` (verify + ກວດຮູບແບບ JPEG/PNG + ຂີດຈຳກັດ 50 MP + EXIF transpose + RGB), `resize_for_detection()` (≤1600 px, ຄືນ scale), `crop_image()`, `make_thumbnail()` (≤320 px); ຍົກ `UnsupportedMediaError`/`ImageTooLargePixelsError`. 11 ການທົດສອບໃນ `tests/unit/test_image_utils.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-017** ຈັດຕັ້ງ `StorageService` (ບັນທຶກດ້ວຍຊື່ UUID, ລຶບ, ສ້າງ URL, cleanup ເມື່ອລົ້ມເຫຼວ). [NFR-004, NFR-006, NFR-010]
  ສຳເລັດເມື່ອ: ການທົດສອບຫົວໜ່ວຍສະແດງວ່າໄຟລ໌ຖືກສ້າງ ແລະ ລຶບ.
  ສຳເລັດ (2026-12-10): `backend/app/services/storage_service.py` — `StorageService` ມີ `save_analysis_image/thumbnail`, `save_reference_image/thumbnail` (ຊື່ UUID, ເຂົ້າລະຫັດ JPEG ໃໝ່, layout §5.3), `delete`/`delete_many` (idempotent, NFR-010), `url_for` (`/media/...`), ການປ້ອງກັນ path traversal (NFR-006). 9 ການທົດສອບໃນ `tests/unit/test_storage_service.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-018** ຈັດຕັ້ງ interface `FaceEngine` ແລະ `InsightFaceEngine`; ໂຫຼດໜຶ່ງຄັ້ງໃນ lifespan ຂອງແອັບ; ເຜີຍສະຖານະຄວາມພ້ອມ. [NFR-009, E-16]
  ສຳເລັດເມື່ອ: `GET /health` ສະແດງ `model_ready: true` ຫຼັງເລີ່ມ.
  ສຳເລັດ (2026-12-10): `backend/app/services/face_engine.py` (`FaceEngine` ABC, `DetectedFace`, `InsightFaceEngine` ກວດຈັບເທິງສຳເນົາ ≤1600 px ແລະ ແປງກອບກັບເປັນ pixel ຂອງຮູບຕົ້ນສະບັບ); `app/main.py` `create_app(engine_factory=None)` + lifespan (init_db, ໂຫຼດໜຶ່ງຄັ້ງ, ລົ້ມເຫຼວ → ບໍ່ພ້ອມ, E-16); `api/v1/health.py` → `GET /api/v1/health`. 2 ການທົດສອບໃນ `tests/api/test_health.py` ຜ່ານ; ການລັນ smoke ດ້ວຍ `buffalo_s` ຈິງຄືນ `model_ready: true`. ruff ສະອາດ.
- [x] **T-019** ຕິດ CORS (ສະເພາະ origin ຂອງ frontend) ແລະ static route `/media`. [NFR-006, AD-12]
  ສຳເລັດເມື່ອ: ບຣາວເຊີສາມາດໂຫຼດຮູບຈາກ `/media`.
  ສຳເລັດ (2026-12-10): `create_app()` ຕອນນີ້ຕິດ `/media` (`StaticFiles` ເທິງ storage root, layout §5.3) ແລະ `CORSMiddleware` ດ້ວຍ `allow_origins=[VISAGE_CORS_ORIGIN]` ເທົ່ານັ້ນ. 4 ການທົດສອບໃນ `tests/api/test_static_and_cors.py` ຜ່ານ (ໄຟລ໌ຖືກສົ່ງ, origin ຖືກອະນຸຍາດ, ອື່ນໆຖືກປະຕິເສດ, preflight); ruff ສະອາດ.
- [x] **T-020** ສ້າງ **FaceEngine ປອມ** ສຳລັບການທົດສອບ (ກອບ ແລະ embedding ທີ່ກຳນົດໄດ້).
  ສຳເລັດເມື່ອ: ການທົດສອບ API ສາມາດລັນໄດ້ໂດຍບໍ່ມີໂມເດລຈິງ.
  ສຳເລັດ (2026-12-10): `backend/tests/fake_engine.py` — `FakeFaceEngine` (ຄລາສຍ່ອຍຂອງ `FaceEngine`, ໜ້າທີ່ກຳນົດໄວ້ ຫຼື ໜ້າກາງໜຶ່ງໜ້າ, embedding one-hot 512-d) + `one_hot_embedding()`; ຖືກໃຊ້ໂດຍການທົດສອບ API (`tests/api/test_health.py`, `test_static_and_cors.py`). 3 ການທົດສອບໃນ `tests/unit/test_fake_engine.py` ຜ່ານ; ruff ສະອາດ.

**ທາງອອກໄລຍະທີ 2:** `/health` OK, ສ້າງຕາຕະລາງແລ້ວ, ການທົດສອບຜ່ານ. ກວດສອບແລ້ວ (60 ການທົດສອບຜ່ານ, smoke ດ້ວຍໂມເດລຈິງ OK).

**ການທົບທວນໄລຍະທີ 2 (2026-12-10): PASS.** ການທົດສອບ/ruff ຜ່ານ; ການເລີ່ມ `buffalo_s` ຈິງ OK; ຂໍ້ຜິດພາດ/DB/ໂມເດລ ກົງກັບ §4–§5. ຄ້າງ: ການ log ເວລາ inference NFR-012 (ໄລຍະທີ 4), ການ deprecate testclient ຂອງ httpx/starlette (ໄລຍະທີ 10), Q-01..Q-09. ໂຄງສ້າງ storage ໃນ `architecture.md` ຖືກປັບໃຫ້ກົງກັບສັນຍາ backend-relative.

## ໄລຍະທີ 3 — API ຄັງຮູບ (ບຸກຄົນ ແລະ ຮູບອ້າງອິງ)
- [x] **T-021** ຈັດຕັ້ງ `GalleryIndex` (ສ້າງ matrix ຈາກ DB, `invalidate`, `match` ແບບສູງສຸດຕໍ່ບຸກຄົນ, ຂີດຈຳກັດ, greedy ໜຶ່ງຕໍ່ໜຶ່ງ). [FR-005, Q-01, E-04, AD-08]
  ສຳເລັດເມື່ອ: ການທົດສອບຫົວໜ່ວຍກວມ: ຄັງຮູບຫວ່າງ, ຈັບຄູ່ໜຶ່ງ, ຕ່ຳກວ່າຂີດຈຳກັດ, ສອງໜ້າແຂ່ງກັນສຳລັບບຸກຄົນດຽວ.
  ສຳເລັດ (2026-12-10): `backend/app/services/gallery_index.py` — `GalleryIndex` (`build`, `build_from_session` ທີ່ຂ້າມໂມເດລອື່ນ, `invalidate`, `is_loaded`) ພ້ອມການຄົ້ນຫາແບບໂຄຊິນ, ສູງສຸດຕໍ່ບຸກຄົນ, `>= threshold`, greedy ໜຶ່ງຕໍ່ໜຶ່ງພ້ອມຄ່າສຳຮອງອັນດັບຖັດໄປ; `MatchResult(person_id, similarity)` ເກັບຄະແນນດີທີ່ສຸດເມື່ອເປັນ Unknown. 9 ການທົດສອບໃນ `tests/unit/test_gallery_index.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-022** `POST /persons` ດ້ວຍຊື່ບໍ່ຊ້ຳແບບບໍ່ສົນໂຕພິມ. [FR-008, E-05]
  ສຳເລັດເມື່ອ: ຊື່ຊ້ຳຄືນ 409 `DUPLICATE_NAME`.
  ສຳເລັດ (2026-12-10): `schemas/person.py` (`PersonCreate` ພ້ອມຕັດຊ່ອງວ່າງ + category Literal, `PersonOut`), `services/person_service.py` (`create_person`, `IntegrityError` → `DuplicateNameError`), `api/v1/persons.py` (`POST /api/v1/persons`, 201) ເຊື່ອມໃນ router; fixture client ໃນ `tests/api/conftest.py` ເທິງ DB ຊົ່ວຄາວ. 4 ການທົດສອບຜ່ານ; ruff ສະອາດ (ຫຼີກ B008 ດ້ວຍ `Annotated[..., Depends(get_db)]`).
- [x] **T-023** `GET /persons` (ຄົ້ນຫາ, ຕົວກອງໝວດ, ການແບ່ງໜ້າ) ແລະ `GET /persons/{id}`. [FR-010]
  ສຳເລັດເມື່ອ: ລາຍການສະແດງຈຳນວນຮູບອ້າງອິງ ແລະ ຮູບຫຍໍ້.
  ສຳເລັດ (2026-12-10): `GET /api/v1/persons` (ຄົ້ນຫາຊື່ `query`, `category`, `page`/`page_size`, ລຽງຕາມຊື່) ແລະ `GET /api/v1/persons/{id}` (ໝາຍເຫດ + ຮູບອ້າງອິງພ້ອມ URL `/media`); `schemas/common.py` `Page[T]`; ຈຳນວນຮູບອ້າງອິງ + ຮູບຫຍໍ້ຂອງຮູບອ້າງອິງຫຼ້າສຸດຜ່ານ query ແບບຈັດກຸ່ມ (ບໍ່ມີ N+1). 7 ການທົດສອບໃໝ່ (11 ໃນ `tests/api/test_persons.py`); ruff ສະອາດ.
- [x] **T-024** `PATCH /persons/{id}`. [FR-011]
  ສຳເລັດເມື່ອ: ປ່ຽນຊື່ເປັນຊື່ທີ່ມີຢູ່ຄືນ 409; ໝວດບໍ່ຖືກຕ້ອງຄືນ 422.
  ສຳເລັດ (2026-12-10): `PersonUpdate` (ບາງສ່ວນ, ຕັດຊ່ອງວ່າງ) + `person_service.update_person` (ສະເພາະຊ່ອງທີ່ສົ່ງມາ; `IntegrityError` → 409) + `PATCH /api/v1/persons/{id}` ຄືນສະຫຼຸບທີ່ອັບເດດ. 6 ການທົດສອບໃໝ່ (16 ໃນ `tests/api/test_persons.py`); ruff ສະອາດ.
- [x] **T-025** `POST /persons/{id}/references` — ອັບໂຫຼດເປັນຊຸດ, ຕ້ອງມີໜ້າດຽວເທົ່ານັ້ນ, ບັນທຶກ embedding, ຜົນຮັບ/ປະຕິເສດຕໍ່ໄຟລ໌, ເຮັດໃຫ້ຄັງຮູບໃໝ່. [FR-009, Q-04, E-06]
  ສຳເລັດເມື່ອ: ໄຟລ໌ 0 ໜ້າ ແລະ 2 ໜ້າຖືກປະຕິເສດດ້ວຍ `NO_FACE` / `MULTIPLE_FACES` ໃນຂະນະທີ່ໄຟລ໌ທີ່ຖືກຕ້ອງໃນຊຸດດຽວກັນຖືກບັນທຶກ.
  ສຳເລັດ (2026-12-10): `POST /api/v1/persons/{id}/references` (multipart `files[]`, ສູງສຸດ 10 → 400) ຜ່ານ `person_service.add_references` — decode/detect ຕໍ່ໄຟລ໌, ໜ້າດຽວເທົ່ານັ້ນ (Q-04), ບັນທຶກຮູບ + ຮູບຫຍໍ້, commit ແຖວ, cleanup ໄຟລ໌ເມື່ອລົ້ມເຫຼວ; ຜົນຕໍ່ໄຟລ໌ `accepted[] {filename,id,image_url,thumb_url,created_at}` / `rejected[] {filename,code,message}`; ຄັງຮູບຖືກເຮັດໃໝ່ເມື່ອມີການບັນທຶກ. `api/deps.py` ໃໝ່ (`FaceEngineDep` → 503 ເມື່ອໂມເດລບໍ່ພ້ອມ, `GalleryIndexDep`, `StorageDep`; storage ຕອນນີ້ຢູ່ເທິງ `app.state` ເພື່ອໃຫ້ການທົດສອບໃຊ້ໂຟນເດີຊົ່ວຄາວຂອງຕົນ). 6 ການທົດສອບໃໝ່; ruff ສະອາດ.
- [x] **T-026** `DELETE /persons/{id}/references/{ref_id}` ແລະ `DELETE /persons/{id}` ພ້ອມ cleanup ໄຟລ໌ ແລະ ເຮັດ index ໃໝ່. [FR-012, NFR-004]
  ສຳເລັດເມື່ອ: ແຖວ DB ແລະ ໄຟລ໌ຫາຍໄປ; ການຈັບຄູ່ບໍ່ໃຊ້ພວກມັນອີກ.
  ສຳເລັດ (2026-12-10): `DELETE /api/v1/persons/{id}/references/{ref_id}` ແລະ `DELETE /api/v1/persons/{id}` (204); `person_service.delete_reference/delete_person` ລຶບແຖວ, ແລ້ວລຶບໄຟລ໌ຮູບ + ຮູບຫຍໍ້, ແລ້ວເຮັດຄັງຮູບໃໝ່; ການລຶບບຸກຄົນອາໄສ FK cascade ແລະ ປະໃຫ້ໜ້າມີ `person_id = NULL` (E-11). 5 ການທົດສອບໃນ `tests/api/test_person_delete.py` ຜ່ານ; ruff ສະອາດ.
- [x] **T-027** ການທົດສອບ API ສຳລັບທັງໝົດຂ້າງເທິງໂດຍໃຊ້ເຄື່ອງຈັກປອມ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ.
  ສຳເລັດ (2026-12-10): ສະຖານະການ end-to-end ດ້ວຍເຄື່ອງຈັກປອມໃນ `tests/api/test_gallery_flow.py` (ສ້າງ → ຄົ້ນຫາ/ຕົວກອງ → ອັບໂຫຼດຮູບອ້າງອິງແບບປະສົມ → ລາຍລະອຽດ/ຮູບຫຍໍ້ → ຮັບຮູ້ → ແກ້ໄຂ → ລຶບຮູບອ້າງອິງ/ບຸກຄົນ). ຊຸດໄລຍະທີ 3: 29 ການທົດສອບ API, ທັງໝົດ 97, ຜ່ານທັງໝົດ; ruff ສະອາດ.

**ທາງອອກໄລຍະທີ 3:** FR-008 … FR-012 ຖືກກວດສອບຜ່ານການທົດສອບ API. ກວດສອບແລ້ວ (2026-12-10).

**ການທົບທວນໄລຍະທີ 3 (2026-12-10): PASS.** Endpoint §4.2 #7–#13 ກົງກັນ; FR-008..FR-012, Q-01/Q-04, E-04/E-05/E-06/E-11 ຖືກກວດສອບ. ສົມມຸດຕິຖານ: `accepted[]` ລວມ `filename`; ລາຍການບຸກຄົນລຽງຕາມຊື່; `thumb_url` = ຮູບອ້າງອິງຫຼ້າສຸດ. ຄ້າງ: ການອັບໂຫຼດຮູບອ້າງອິງບໍ່ມີຂີດຈຳກັດ MB (ພຽງ decode + ຂີດຈຳກັດ pixel) — ຕັດສິນໃນການເຮັດໃຫ້ແຂງແກ່ນໄລຍະທີ 10.

## ໄລຍະທີ 4 — API ການວິເຄາະ
- [x] **T-028** ການກວດສອບການອັບໂຫຼດ: ປະເພດໂດຍ decode, ຂີດຈຳກັດຂະໜາດ, ຂີດຈຳກັດ pixel. [FR-002, E-10]
  ສຳເລັດເມື່ອ: ປະເພດຜິດ → 415, ໃຫຍ່ເກີນ → 413, ເສຍຫາຍ → 422/415 ພ້ອມລະຫັດທີ່ຖືກ.
  ສຳເລັດ (2026-12-10): `services/analysis_service.py` `decode_upload()` — ຂີດຈຳກັດ `VISAGE_MAX_UPLOAD_MB` → 413 `FILE_TOO_LARGE`, ກວດ JPEG/PNG ດ້ວຍ decode → 415 `UNSUPPORTED_MEDIA` (ເສຍຫາຍກໍຄືກັນ), ຂີດຈຳກັດ 50 MP → 422 `IMAGE_TOO_LARGE_PIXELS`; ຄືນຮູບ RGB. 6 ການທົດສອບໃນ `tests/unit/test_analysis_upload.py` ຜ່ານ; ruff ສະອາດ. ການເຊື່ອມ HTTP ມາພ້ອມ `POST /analyses` (T-029).
- [x] **T-029** `AnalysisService.analyze`: decode → ສຳເນົາຫຍໍ້ → detect/embed → ແປງກອບກັບ → ຈຳກັດ 50 ໜ້າ → match → ບັນທຶກໃນທຸລະກຳດຽວພ້ອມຊື່ໂມເດລ ແລະ ຂີດຈຳກັດ. [FR-001, FR-003, FR-005, E-02, NFR-011, AD-06, AD-07]
  ສຳເລັດເມື່ອ: `POST /analyses` ຄືນ Analysis ເຕັມສຳລັບຮູບທົດສອບຫຼາຍໜ້າ.
  ສຳເລັດ (2026-12-10): `analysis_service.analyze()` (ວັດເວລາ detect/embed, ຈຳກັດ `max_faces`, ຂີດຈຳກັດຈາກຕາຕະລາງ `settings` ພ້ອມຄ່າສຳຮອງ 0.45, ສ້າງຄັງຮູບແບບ lazy, ໄຟລ໌ຮູບ + ແຖວ Analysis ແລະ Face ໃນທຸລະກຳດຽວພ້ອມ cleanup ເມື່ອລົ້ມເຫຼວ); `schemas/analysis.py`; `POST /api/v1/analyses` (201, Analysis ເຕັມພ້ອມໜ້າ). 6 ການທົດສອບໃນ `tests/api/test_analyses.py` ຜ່ານ (ຫຼາຍໜ້າ, ຈັບຄູ່ໄດ້, 413/415, ຈຳກັດ); ruff ສະອາດ. `thumb_path` ຍັງຫວ່າງຈົນຮອດ T-030.
- [x] **T-030** ສ້າງຮູບຫຍໍ້ຂອງການວິເຄາະ ແລະ ບັນທຶກຮູບທີ່ເຂົ້າລະຫັດໃໝ່.
  ສຳເລັດເມື່ອ: URL ທັງສອງໂຫຼດໄດ້ຈາກ `/media`.
  ສຳເລັດ (2026-12-10): `analyze()` ບັນທຶກຮູບທີ່ເຂົ້າລະຫັດໃໝ່ (`uploads/{uuid}.jpg`) ແລະ ຮູບຫຍໍ້ ≤320 px (`thumbs/a_{uuid}.jpg`), ທັງສອງຖືກລຶບຖ້າການບັນທຶກ ຫຼື commit ລົ້ມເຫຼວ; ຄຳຕອບຕອນນີ້ຄືນ `thumb_url` ຈິງ. ການທົດສອບຢືນຢັນວ່າ URL ທັງສອງໂຫຼດໄດ້ ແລະ ຮູບຫຍໍ້ເປັນ 320×240. 110 ການທົດສອບຜ່ານ; ruff ສະອາດ.
- [x] **T-031** ກໍລະນີບໍ່ມີໜ້າ ແລະ ຄັງຮູບຫວ່າງ ຄືນຂໍ້ມູນທີ່ຖືກສຳລັບຂໍ້ຄວາມ UI. [FR-007, E-01]
  ສຳເລັດເມື່ອ: ການທົດສອບກວດ `face_count = 0` ແລະ ຜົນທີ່ເປັນ Unknown ທັງໝົດ.
  ສຳເລັດ (2026-12-10): ການທົດສອບຢືນຢັນວ່າຮູບ 0 ໜ້າຄືນ 201 ພ້ອມ `face_count: 0` ແລະ `faces: []` (E-01) ແລະ ຄັງຮູບຫວ່າງຄືນທຸກໜ້າເປັນ `auto_unknown` ພ້ອມ `person: null`, `similarity: null`. 2 ການທົດສອບໃໝ່ (9 ໃນ `tests/api/test_analyses.py`); ທັງໝົດ 112 ຜ່ານ; ruff ສະອາດ.
- [x] **T-032** ການຈັດການຄວາມລົ້ມເຫຼວ: ຈຳລອງຂໍ້ຜິດພາດ engine/DB/disk ແລະ ຢືນຢັນການ rollback ແລະ cleanup ໄຟລ໌. [NFR-010, E-17]
  ສຳເລັດເມື່ອ: ບໍ່ມີແຖວ ຫຼື ໄຟລ໌ກຳພ້າຄົງເຫຼືອຫຼັງການລົ້ມເຫຼວທີ່ຖືກບັງຄັບ.
  ສຳເລັດ (2026-12-10): `tests/api/test_analysis_failures.py` ບັງຄັບໃຫ້ເກີດຂໍ້ຜິດພາດ engine, ການ commit DB ລົ້ມເຫຼວ ແລະ ຂໍ້ຜິດພາດ disk ຂອງຮູບຫຍໍ້; ແຕ່ລະກໍລະນີຄືນ 500 `INTERNAL_ERROR` ແລະ ບໍ່ເຫຼືອແຖວ Analysis/Face ແລະ ໄຟລ໌ໃນ storage. Client ທົດສອບຕອນນີ້ໃຊ້ `raise_server_exceptions=False`. 3 ການທົດສອບໃໝ່; ທັງໝົດ 115 ຜ່ານ; ruff ສະອາດ.
- [x] **T-033** `GET /analyses` (ແບ່ງໜ້າ, ໃໝ່ສຸດກ່ອນ), `GET /analyses/{id}`. [FR-015, FR-016]
  ສຳເລັດເມື່ອ: ການທົດສອບລຳດັບ ແລະ ການແບ່ງໜ້າຜ່ານ.
  ສຳເລັດ (2026-12-10): `GET /api/v1/analyses` (`page`/`page_size`, `created_at DESC, id DESC`, `Page[AnalysisSummary]`) ແລະ `GET /api/v1/analyses/{id}` (AnalysisOut ເຕັມ; 404 `NOT_FOUND`); `analysis_service.list_analyses/get_analysis`. 3 ການທົດສອບໃໝ່ (12 ໃນ `tests/api/test_analyses.py`); ທັງໝົດ 118 ຜ່ານ; ruff ສະອາດ.
- [x] **T-034** `DELETE /analyses/{id}` ລຶບແຖວ ແລະ ໄຟລ໌. [FR-017]
  ສຳເລັດເມື່ອ: ໄຟລ໌ຫາຍຈາກດິສ (ການທົດສອບ).
  ສຳເລັດ (2026-12-10): `DELETE /api/v1/analyses/{id}` (204; 404 ເມື່ອບໍ່ພົບ) ຜ່ານ `analysis_service.delete_analysis` — ແຖວ DB ກ່ອນ (ໜ້າ cascade), ແລ້ວໄຟລ໌ຮູບ + ຮູບຫຍໍ້. 2 ການທົດສອບໃໝ່ (14 ໃນ `tests/api/test_analyses.py`); ທັງໝົດ 120 ຜ່ານ; ruff ສະອາດ.
- [x] **T-035** Log ເວລາ inference ຂອງແຕ່ລະການວິເຄາະ ແລະ ບັນທຶກ `inference_ms`. [NFR-012]
  ສຳເລັດເມື່ອ: ຄ່າມີໃນຄຳຕອບ ແລະ log.
  ສຳເລັດ (2026-12-10): `analysis_service` log `analysis inference model=… faces=… inference_ms=…` (logger `visage.analysis`) ແລະ `inference_ms` ຢູ່ໃນແຖວ Analysis ແລະ ໃນທຸກຄຳຕອບ. ການທົດສອບໃຊ້ `caplog` + ການຢືນຢັນຄຳຕອບ. ທັງໝົດ 121 ຜ່ານ; ruff ສະອາດ.

**ທາງອອກໄລຍະທີ 4:** FR-001 … FR-007, FR-015 … FR-017 ຖືກກວດສອບ; ການລັນ end-to-end ຄັ້ງທຳອິດດ້ວຍ **ໂມເດລຈິງ** ເທິງຮູບຕົວຢ່າງ. ກວດສອບແລ້ວ (2026-12-10): `backend/scripts/phase4_e2e.py` → `eval/results/phase4_e2e.txt` (Obama ຈັບຄູ່ 0.7346, Biden ບໍ່ຮູ້ຈັກ 0.0310, inference 117–133 ms, URL ສື່ໂຫຼດໄດ້).

**ການທົບທວນໄລຍະທີ 4 (2026-12-10): PASS.** ຊຸດ API ດ້ວຍເຄື່ອງຈັກປອມ ບວກກັບການລັນ `buffalo_s` ຈິງ ກວມ FR-001..FR-007, FR-015..FR-017; NFR-001 (inference ≈0.15 s), NFR-010 (ຄວາມລົ້ມເຫຼວທີ່ບັງຄັບບໍ່ເຫຼືອ orphan), NFR-011 (ບັນທຶກໂມເດລ + ຂີດຈຳກັດ), NFR-012 (log request + inference). ຄ້າງ: ການຕັດຕາມ E-02 ບໍ່ຖືກສະແດງໃນຄຳຕອບ (ມີພຽງ `face_count`); ຄຳຖາມຂີດຈຳກັດ MB ຂອງການອັບໂຫຼດຮູບອ້າງອິງຈາກການທົບທວນໄລຍະທີ 3.

## ໄລຍະທີ 5 — API ການຕິດປ້າຍ, ການແກ້ໄຂ, ການຕັ້ງຄ່າ
- [x] **T-036** `PUT /analyses/{id}/faces/{face_id}/label`: ມອບໝາຍໃຫ້ Person ທີ່ມີຢູ່, ສ້າງ Person ໃໝ່, ຫຼື ໝາຍເປັນ Unknown; ຕັ້ງ `label_status`. [FR-013, FR-014, Q-05]
  ສຳເລັດເມື່ອ: ທັງສາມເສັ້ນທາງເຮັດວຽກ ແລະ ຄົງຢູ່.
  ສຳເລັດ (2026-12-10): `PUT /api/v1/analyses/{id}/faces/{face_id}/label` (person ທີ່ມີຢູ່ → `manual_assigned`; `new_person` ຖືກສ້າງໃນທຸລະກຳດຽວ, ຊື່ຊ້ຳ → 409; ບໍ່ມີທັງສອງ → `manual_unknown`; ມີທັງສອງ → 422; ໜ້າຕ້ອງເປັນຂອງການວິເຄາະນັ້ນ). `add_as_reference` (ຄ່າເລີ່ມຕົ້ນ true) ຕັດຮູບທີ່ບັນທຶກໄວ້ ແລະ ລົງທະບຽນ embedding ທີ່ເກັບໄວ້ຂອງໜ້າເປັນຮູບອ້າງອິງ, ແລ້ວເຮັດຄັງຮູບໃໝ່ (Architecture §4.4); T-037 ກວມການກວດສອບດ້ວຍໂມເດລຈິງ. `schemas/analysis.py` `FaceLabelUpdate`/`NewPersonIn`; 10 ການທົດສອບໃນ `tests/api/test_face_labels.py`; ທັງໝົດ 131 ຜ່ານ; ruff ສະອາດ.
- [x] **T-037** "ເພີ່ມເປັນຮູບອ້າງອິງ": ຕັດໜ້າ, ບັນທຶກໄຟລ໌ ແລະ ຮູບຫຍໍ້, ຄັດລອກ embedding ທີ່ເກັບໄວ້ເປັນຮູບອ້າງອິງໃໝ່, ເຮັດຄັງຮູບໃໝ່. [FR-013]
  ສຳເລັດເມື່ອ: ຈຳນວນຮູບອ້າງອິງ +1; ຮູບໃໝ່ຂອງບຸກຄົນນັ້ນຖືກຮັບຮູ້ໄດ້ພາຍຫຼັງ (ການກວດດ້ວຍໂມເດລຈິງ).
  ສຳເລັດ (2026-12-10): ພຶດຕິກຳຖືກຈັດຕັ້ງໃນ T-036; ການກວດສອບດ້ວຍໂມເດລຈິງໃນ `backend/scripts/t037_add_reference.py` → `eval/results/t037_add_reference.txt`: ໜ້າໃນຄັງຮູບຫວ່າງເປັນ Unknown → ຕິດປ້າຍດ້ວຍ `add_as_reference` → reference_count 1 → ຮູບ Obama ທີສອງຖືກຮັບຮູ້ທີ່ 0.7346 (≥ 0.45). 131 ການທົດສອບຜ່ານ; ruff ສະອາດ.
- [x] **T-038** `GET /settings`, `PUT /settings` ດ້ວຍການກວດ 0–1; ໃຊ້ກັບການວິເຄາະໃໝ່ເທົ່ານັ້ນ. [FR-018, E-12]
  ສຳເລັດເມື່ອ: 1.5 → 422; ການວິເຄາະເກົ່າຍັງຄົງ `threshold_used` ຂອງຕົນ.
  ສຳເລັດ (2026-12-10): `GET /api/v1/settings` (`match_threshold`, `max_upload_mb`, `max_faces` ພ້ອມຄ່າສຳຮອງຈາກ config/0.45) ແລະ `PUT /api/v1/settings` (`match_threshold` 0–1, ຖ້າບໍ່ດັ່ງນັ້ນ 422); `services/settings_service.py` ບັນທຶກຂີດຈຳກັດ, `analyze()` ອ່ານຕໍ່ request ດັ່ງນັ້ນມີພຽງການວິເຄາະໃໝ່ທີ່ປ່ຽນ (E-12). 5 ການທົດສອບໃນ `tests/api/test_settings.py`; ທັງໝົດ 136 ຜ່ານ; ruff ສະອາດ.
- [x] **T-039** ການທົດສອບ API ສຳລັບ T-036 … T-038.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ.
  ສຳເລັດ (2026-12-10): `tests/api/test_tagging_settings_flow.py` — ການປ່ຽນຂີດຈຳກັດກະທົບສະເພາະການວິເຄາະໃໝ່ (E-12), ບຸກຄົນໃໝ່ + ຮູບອ້າງອິງຖືກຮັບຮູ້ໃນການວິເຄາະຕໍ່ໄປ, ການແກ້ໄຂແບບຄູ່ມືໄປຫາບຸກຄົນອື່ນໂດຍບໍ່ມີຮູບອ້າງອິງ. 3 ການທົດສອບໃໝ່; ທັງໝົດ 139 ຜ່ານ; ruff ສະອາດ.

**ທາງອອກໄລຍະທີ 5:** FR-013, FR-014, FR-018 ຖືກກວດສອບ. **Backend MVP ສຳເລັດ.** ກວດສອບແລ້ວ (2026-12-10) ຜ່ານຊຸດ API ດ້ວຍເຄື່ອງຈັກປອມ ບວກກັບການລັນ T-037 ດ້ວຍໂມເດລຈິງ.

**ການທົບທວນໄລຍະທີ 5 (2026-12-10): PASS.** Endpoint §4.2 #6 ແລະ §4.4 ກົງກັນ: ເສັ້ນທາງ assign/ບຸກຄົນໃໝ່/Unknown ຄົງຢູ່, `add_as_reference` ເປີດເປັນຄ່າເລີ່ມຕົ້ນ, ການເຮັດຄັງຮູບໃໝ່, ຂີດຈຳກັດ 0–1 ກະທົບສະເພາະການວິເຄາະໃໝ່ (E-12), Q-05 ຖືກເຄົາລົບ. ໝາຍເຫດ: ປ້າຍແບບຄູ່ມືຍັງເກັບ `similarity` ອັດຕະໂນມັດ; ການຕິດປ້າຍຄືນດ້ວຍ add-as-reference ອາດເຮັດໃຫ້ຮູບອ້າງອິງຊ້ຳ (ຄ້າຍ E-07); ຄ່າສຳຮອງ `0.45` ຊ້ຳໃນ `init_db`/`settings_service`. ຄ້າງ (ສືບຕໍ່): ການຕັດ E-02 ບໍ່ຖືກສະແດງໃນ API, ການອັບໂຫຼດຮູບອ້າງອິງບໍ່ມີຂີດຈຳກັດ MB, ການ deprecate testclient ຂອງ httpx/starlette, Q-01..Q-09.

## ໄລຍະທີ 6 — ພື້ນຖານ frontend
- [x] **T-040** ຕັ້ງ Vite dev proxy ສຳລັບ `/api` ແລະ `/media`; ສ້າງ HTTP client ພ້ອມການແປລະຫັດຂໍ້ຜິດພາດ.
  ສຳເລັດເມື່ອ: ການເອີ້ນ Settings ຈາກບຣາວເຊີຄືນຂໍ້ມູນ.
  ສຳເລັດ (2026-12-10): `vite.config.ts` proxy `/api` ແລະ `/media` → `:8000`; `src/api/http.ts` (fetch wrapper, `ApiError` ພ້ອມລະຫັດ backend, ການແປ `ERROR_MESSAGES`, ຈັດການ 204/network) + `src/api/settings.ts` (`getSettings`/`updateSettings`); 5 ການທົດສອບ Vitest. ກວດຜ່ານ proxy: `GET http://localhost:5173/api/v1/settings` → `{match_threshold: 0.45, max_upload_mb: 10, max_faces: 50}`. `npm test`, `npm run lint`, `npm run build` ຜ່ານ.
- [x] **T-041** ກຳນົດປະເພດ TypeScript ສຳລັບ Person, Analysis, Face, Settings, Error.
  ສຳເລັດເມື່ອ: ໂມດູນ API compile ໄດ້ໂດຍບໍ່ມີ `any`.
  ສຳເລັດ (2026-12-10): `src/types/` — `person.ts` (Category, Reference, PersonSummary/Detail, create/update, ຜົນການອັບໂຫຼດຮູບອ້າງອິງ), `analysis.ts` (LabelStatus, Bbox, PersonBrief, Face, AnalysisSummary/Analysis, FaceLabelUpdate), `settings.ts`, `common.ts` (`Page<T>`), `error.ts` (`ErrorBody`), barrel `index.ts`; `api/settings.ts` ແລະ `api/http.ts` ຕອນນີ້ import ຈາກ `types/`; ບໍ່ມີ `any` ໃນ `src`. `npm test`, `npm run lint`, `npm run build` ຜ່ານ.
- [x] **T-042** ສ້າງ router, layout ຂອງແອັບ (nav: Analyze, People, History, Settings) ແລະ Pinia store.
  ສຳເລັດເມື່ອ: ທຸກ route ສະແດງ placeholder.
  ສຳເລັດ (2026-12-10): `src/router/index.ts` (`/`→`/analyze`, `/analyze`, `/people`, `/people/:id`, `/history`, `/analyses/:id`, `/settings`); layout `App.vue` ພ້ອມ nav; ຫົກ view placeholder; `stores/{settings,persons,analyses}.ts` (settings store ເຊື່ອມກັບ API). 7 ການທົດສອບ route ໃນ `src/App.spec.ts`; `npm test` 12 ຜ່ານ, lint/build ຜ່ານ.
- [x] **T-043** ຄອມໂປເນັນຮ່ວມ: `ConfirmDialog`, `ToastHost`, ຄອມໂປເນັນການໂຫຼດ ແລະ ສະຖານະຫວ່າງ.
  ສຳເລັດເມື່ອ: ຖືກໃຊ້ໂດຍຢ່າງໜ້ອຍໜຶ່ງໜ້າ.
  ສຳເລັດ (2026-12-10): `components/ConfirmDialog.vue`, `LoadingState.vue`, `EmptyState.vue`, `ToastHost.vue` + `composables/useToast.ts`; `ToastHost` ຕິດໃນ layout ຂອງແອັບ; ໜ້າ History ແລະ People ສະແດງສະຖານະ loading/empty ຈາກ store ຂອງຕົນ; ConfirmDialog ມີການທົດສອບຄອມໂປເນັນ ແລະ ຖືກເຊື່ອມໃນໜ້າທີ່ມີການລຶບ (T-049). 5 ການທົດສອບໃໝ່ (ທັງໝົດ 17 frontend); lint/build ຜ່ານ.
- [x] **T-044** ເພີ່ມປະກາດດ້ານຈັນຍາບັນໃນ footer ຫຼື ໜ້າ Settings. [NFR-005]
  ສຳເລັດເມື່ອ: ປະກາດເຫັນໄດ້ໃນທຸກໜ້າ ຫຼື ໃນ Settings.
  ສຳເລັດ (2026-12-10): footer ໃນ layout ຂອງແອັບພ້ອມປະກາດ NFR-005 (ການໃຊ້ທາງວິຊາການ, ຮັບຮູ້ສະເພາະຄັງຮູບທີ່ລົງທະບຽນ, ຮູບອ້າງອິງທີ່ຖືກກົດໝາຍ/ມີຄວາມຍິນຍອມ, ບໍ່ມີຖານຂໍ້ມູນຄົນດັງ ຫຼື ການຂູດຂໍ້ມູນ, ປະມວນຜົນໃນເຄື່ອງທ້ອງຖິ່ນ); ການທົດສອບ route ຢືນຢັນທຸກໜ້າ. 17 ການທົດສອບ frontend; lint/build ຜ່ານ.

**ທາງອອກໄລຍະທີ 6:** SPA ເລີ່ມທຽບກັບ API, route ສະແດງ, client ແລະ store ພ້ອມ. ກວດສອບແລ້ວ (2026-12-10).

**ການທົບທວນໄລຍະທີ 6 (2026-12-10): PASS.** 17 ການທົດສອບ frontend, lint ແລະ build ຜ່ານ; proxy ກວດສົດແລ້ວ; `src/` ກົງກັບໂຄງສ້າງໃນ architecture. ໝາຍເຫດ: ປະກາດດ້ານຈັນຍາບັນຢູ່ໃນ footer (ໜ້າວຽກອະນຸຍາດ footer ຫຼື Settings); ມີພຽງໂມດູນ API ຂອງ settings ຈົນເຖິງຕອນນີ້ (ໂມດູນ persons/analyses ມາພ້ອມ view ຂອງມັນ); store `persons`/`analyses` ເປັນໂຄງ skeleton ທີ່ມີແຕ່ state; `ConfirmDialog` ໄດ້ຮັບການເຊື່ອມໜ້າຄັ້ງທຳອິດໃນ T-049. ຄ້າງ: 5 ຄຳແນະນຳ npm ລະດັບ moderate ສຳລັບ dev ເທົ່ານັ້ນ; ຄຳແນະນຳປະສິດທິພາບການສ້າງ jsdom ຂອງ Vitest.

## ໄລຍະທີ 7 — UI: ບຸກຄົນ ແລະ ຮູບອ້າງອິງ
- [x] **T-045** ລາຍການ `PersonsView` ພ້ອມການຄົ້ນຫາ ແລະ ຕົວກອງໝວດ. [FR-010]
  ສຳເລັດເມື່ອ: ສະແດງຮູບຫຍໍ້, ຊື່, ໝວດ, ຈຳນວນຮູບ.
  ສຳເລັດ (2026-12-10): `src/api/persons.ts` (`listPersons` ພ້ອມ query/category/page) + persons store `load()`; `PersonsView` ພ້ອມຊ່ອງຄົ້ນຫາ, select ໝວດ, ກອບ card (ຮູບຫຍໍ້ ຫຼື ຕົວອັກສອນທຳອິດແທນ, ຊື່, ປ້າຍໝວດ, ຈຳນວນຮູບ), ການແບ່ງໜ້າ, ສະຖານະ loading/empty/error. 5 ການທົດສອບໃໝ່ (store + view); 22 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-046** `PersonForm` (ສ້າງ/ແກ້ໄຂ) ພ້ອມການກວດສອບ ແລະ ຂໍ້ຄວາມຊື່ຊ້ຳ. [FR-008, FR-011, US-005, US-007]
  ສຳເລັດເມື່ອ: ຊື່ຊ້ຳສະແດງ "Name already exists".
  ສຳເລັດ (2026-12-10): `api/persons.ts` `createPerson`/`updatePerson`/`getPerson`; `components/PersonForm.vue` (ຊື່ຈຳເປັນ, select ໝວດ, ໝາຍເຫດ, ສ້າງ POST / ແກ້ໄຂ PATCH, ຊື່ຊ້ຳ → "Name already exists."); ເຊື່ອມໃນໜ້າ People ຜ່ານ "Add person" + ແຈ້ງເຕືອນສຳເລັດ + ໂຫຼດລາຍການໃໝ່. 4 ການທົດສອບ; 26 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-047** `PersonDetailView` ພ້ອມກອບຮູບອ້າງອິງ. [FR-010]
  ສຳເລັດເມື່ອ: ຮູບອ້າງອິງສະແດງເປັນຮູບຫຍໍ້.
  ສຳເລັດ (2026-12-10): `PersonDetailView` ໂຫຼດ `GET /persons/{id}`; ຊື່, ໝວດ, ຈຳນວນຮູບອ້າງອິງ, ໝາຍເຫດ, ກອບຮູບຫຍໍ້ຮູບອ້າງອິງ (ລິ້ງໄປຮູບເຕັມ), ສະຖານະຫວ່າງ, ລິ້ງກັບ, ແກ້ໄຂຜ່ານ `PersonForm`. 3 ການທົດສອບ; 29 ການທົດສອບ frontend, lint/build ຜ່ານ (ການທົດສອບ route ຂອງ App ຕອນນີ້ stub ຄຳຕອບ API ຕາມ URL).
- [x] **T-048** `ReferenceUploader` ພ້ອມການເລືອກຫຼາຍໄຟລ໌ ແລະ ລາຍການຜົນຕໍ່ໄຟລ໌ (ຮັບ / ປະຕິເສດ + ເຫດຜົນ). [FR-009, US-006]
  ສຳເລັດເມື່ອ: ຊຸດປະສົມສະແດງທັງສອງຜົນ.
  ສຳເລັດ (2026-12-10): `api/persons.ts` `uploadReferences` (FormData `files[]`); `ReferenceUploader.vue` — ເລືອກ JPEG/PNG ຫຼາຍໄຟລ໌, ຈຳກັດ 10 ໄຟລ໌ຝັ່ງ client, ປຸ່ມອັບໂຫຼດ, ຜົນຕໍ່ໄຟລ໌ ✓ ເພີ່ມແລ້ວ / ✗ ເຫດຜົນ (ແປລະຫັດເປັນຂໍ້ຄວາມທີ່ເປັນມິດ); ເຊື່ອມໃນ `PersonDetailView` (ແຈ້ງເຕືອນສຳເລັດ + ໂຫຼດໃໝ່). 3 ການທົດສອບ; 32 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-049** ລຶບຮູບອ້າງອິງ ແລະ ລຶບບຸກຄົນພ້ອມການຢືນຢັນ. [FR-012, US-008]
  ສຳເລັດເມື່ອ: ຍົກເລີກບໍ່ເຮັດຫຍັງ; ຢືນຢັນລຶບ ແລະ ໂຫຼດລາຍການໃໝ່.
  ສຳເລັດ (2026-12-10): `api/persons.ts` `deleteReference`/`deletePerson`; `PersonDetailView` ໄດ້ຮັບ "Delete person" ແລະ ການກະທຳ "Remove" ຕໍ່ຮູບຫຍໍ້ຜ່ານ `ConfirmDialog` (ຍົກເລີກບໍ່ເຮັດຫຍັງ; ຢືນຢັນລຶບ, ແຈ້ງເຕືອນ, ແລະ ໂຫຼດຮູບອ້າງອິງໃໝ່ ຫຼື ກັບໄປ `/people`). 3 ການທົດສອບ; 35 ການທົດສອບ frontend, lint/build ຜ່ານ.

**ທາງອອກໄລຍະທີ 7:** ການທົດສອບຄອມໂປເນັນກວມຂະບວນການ (ສ້າງ/ແກ້ໄຂພ້ອມຂໍ້ຄວາມຊ້ຳ, ກອບຮູບອ້າງອິງ, ຜົນການອັບໂຫຼດ, ການຢືນຢັນລຶບ); ການລັນດ້ວຍມືໃນບຣາວເຊີຍັງຄ້າງຢູ່ໃນໄລຍະທີ 10.
**ການທົບທວນໄລຍະທີ 7 (2026-12-10): PASS.** FR-008..FR-012 ແລະ US-005..US-008 ຖືກກວດສອບ; 35 ການທົດສອບ frontend, lint/build ຜ່ານ. ໝາຍເຫດ: dialog ລຶບບໍ່ມີສະຖານະ busy (ຢືນຢັນສອງຄັ້ງອາດສົ່ງ DELETE ຊ້ຳ); uploader ຍັງເກັບໄຟລ໌ທີ່ເລືອກຫຼັງອັບໂຫຼດ; add-person ບໍ່ reset ຕົວກອງທີ່ເປີດຢູ່; `ConfirmDialog` ຂາດການຈັດການ Escape/focus; ຂະບວນການສ້າງ/ແກ້ໄຂ People ຖືກກວມພຽງແຕ່ຜ່ານການທົດສອບຫົວໜ່ວຍ `PersonForm`.

## ໄລຍະທີ 8 — UI: ການວິເຄາະ, overlay, ການຕິດປ້າຍ
- [x] **T-050** `ImageUploader` ພ້ອມ drag-drop, ກວດປະເພດ/ຂະໜາດຝັ່ງ client, ຕົວຊີ້ການໂຫຼດ. [FR-001, FR-002, US-001]
  ສຳເລັດເມື່ອ: ໄຟລ໌ຜິດສະແດງຂໍ້ຄວາມກ່ອນ ຫຼື ຫຼັງອັບໂຫຼດ.
  ສຳເລັດ (2026-12-10): `api/analyses.ts` `analyzeImage` (FormData field `image` → `POST /api/v1/analyses`); `components/ImageUploader.vue` — ເຂດ drag-drop + ເລືອກໄຟລ໌, ກວດ JPEG/PNG ແລະ `max_upload_mb` ຝັ່ງ client ກ່ອນອັບໂຫຼດ, ສະຫຼຸບໄຟລ໌ທີ່ເລືອກ, `LoadingState` ຂະນະວິເຄາະ, ແປການປະຕິເສດຈາກເຊີບເວີ (UNSUPPORTED_MEDIA → "Unsupported or corrupted image."); ເຊື່ອມໃນ `AnalyzeView` (ຂີດຈຳກັດຈາກ settings, ສະຫຼຸບຈຳນວນໜ້າ). 5 ການທົດສອບ; 40 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-051** `FaceOverlay` ວາດກອບ ແລະ ປ້າຍທີ່ຂະຫຍາຍຕາມຮູບທີ່ສະແດງ; ຮອງຮັບການປັບຂະໜາດໜ້າຕ່າງ. [FR-004, NFR-007, AD-06, US-002]
  ສຳເລັດເມື່ອ: ກອບຍັງກົງກັນໃນຫຼາຍຄວາມກວ້າງ.
  ສຳເລັດ (2026-12-10): `components/FaceOverlay.vue` — `<img>` ບວກ SVG ທີ່ວາງແບບ absolute ໂດຍ `viewBox` ເປັນຂະໜາດຮູບຕົ້ນສະບັບ (AD-06), ໜຶ່ງ `rect` ຕໍ່ໜ້າໃນ pixel ຕົ້ນສະບັບ, `vector-effect="non-scaling-stroke"`; ປ້າຍ HTML ຢູ່ມຸມກອບ (`Name · 73%`, `Unknown` ສີແດງ, ກອບເສັ້ນປະ). ການຂະຫຍາຍເປັນສັດສ່ວນຜ່ານ viewBox — ບໍ່ຕ້ອງ listener ປັບຂະໜາດ. ເຊື່ອມໃນ `AnalyzeView`. 4 ການທົດສອບ; 44 ການທົດສອບ frontend, lint/build ຜ່ານ. ການກົງກັນຂອງ pixel ໃນຫຼາຍຄວາມກວ້າງຈະຖືກຢືນຢັນໃນການກວດບຣາວເຊີ (T-065).
- [x] **T-052** `FaceList` ພ້ອມປ້າຍ, ຄະແນນ, ການຊີ້/ຄລິກທີ່ຊິງກັບກອບ; ຮູບແບບແຕກຕ່າງສຳລັບ Unknown. [FR-006, US-003]
  ສຳເລັດເມື່ອ: ການຊີ້ແຖວໃນລາຍການເນັ້ນກອບ.
  ສຳເລັດ (2026-12-10): `components/FaceList.vue` — ໜຶ່ງແຖວຕໍ່ໜ້າພ້ອມຊື່ (ຫຼື "Unknown", ສີແດງ + ກອບເສັ້ນປະ) ແລະ ຄະແນນ (`73%` / `—`); `mouseenter`/`focus` ສົ່ງ `hover`, `click` ສົ່ງ `select`. `FaceOverlay` ໄດ້ຮັບ `activeFaceId`, `hover`/`select` ຈາກກອບ ແລະ ປ້າຍ, ແລະ ຮູບແບບ `active`; `AnalyzeView` ຖື state hover + selection (hover ທັບ selection) ແລະ ວາງ overlay ກັບລາຍການຂ້າງກັນ. 7 ການທົດສອບ; 51 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-053** ສະຖານະຫວ່າງ: "No faces detected" ແລະ "Add people to your gallery". [FR-007, US-004]
  ສຳເລັດເມື່ອ: ທັງສອງປາກົດໃນສະຖານະການທີ່ຖືກ.
  ສຳເລັດ (2026-12-10): `AnalyzeView` ສະແດງ `EmptyState` "No faces detected" ເມື່ອ `face_count === 0` (ການວິເຄາະຍັງຖືກບັນທຶກ); ຖ້າບໍ່ດັ່ງນັ້ນ ຖ້າຄັງຮູບຫວ່າງ (ກວດດ້ວຍ `GET /persons?page=1&page_size=1` → `total === 0`) ຈະສະແດງຄຳແນະນຳລິ້ງໄປ `/people` ("Add people to your gallery"). ຈຳນວນຖືກໂຫຼດຕອນ mount ແລະ ການກວດທີ່ລົ້ມເຫຼວພຽງແຕ່ເຊື່ອງຄຳແນະນຳ. 3 ການທົດສອບ; 54 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-054** `AssignFaceDialog`: ເລືອກ Person ທີ່ມີຢູ່ (ຄົ້ນຫາໄດ້), ສ້າງ Person ໃໝ່, ຊ່ອງ "Add as reference" (ເປີດເປັນຄ່າເລີ່ມຕົ້ນ), "Mark as Unknown". [FR-013, FR-014, US-009, US-010]
  ສຳເລັດເມື່ອ: ປ້າຍອັບເດດທັນທີ ແລະ ຍັງຄົງຢູ່ຫຼັງໂຫຼດໃໝ່.
  ສຳເລັດ (2026-12-10): `api/analyses.ts` `labelFace`; `components/AssignFaceDialog.vue` — ຄົ້ນຫາ person ທີ່ມີຢູ່ (`GET /persons?query=`), ຊື່/ໝວດ person ໃໝ່, "Add this face as a reference photo" ຖືກໝາຍເປັນຄ່າເລີ່ມຕົ້ນ, "Mark as Unknown" ສົ່ງ `{}` (Q-05); 409 → "Name already exists." ແຖວ `FaceList` ໄດ້ຮັບປຸ່ມ "Assign"; `AnalyzeView` ແທນໜ້າທີ່ຄືນມາໃນ state (ຊື່/ຄະແນນອັບເດດທັນທີ), ແຈ້ງເຕືອນ ແລະ ໂຫຼດຈຳນວນຄັງຮູບໃໝ່. 8 ການທົດສອບ; 62 ການທົດສອບ frontend, lint/build ຜ່ານ. ການຄົງຢູ່ຫຼັງໂຫຼດໃໝ່ອາໄສ `PUT .../label` ຂອງ backend (ກວດໃນ T-036/T-037).
- [x] **T-055** ສະແດງໝາຍເຫດເມື່ອມີໜ້າຖືກຂ້າມເພາະຂີດຈຳກັດ 50 ໜ້າ. [E-02]
  ສຳເລັດເມື່ອ: ຂໍ້ຄວາມເຫັນໃນການທົດສອບເກີນຂີດຈຳກັດ.
  ສຳເລັດ (2026-12-10): backend — ຖັນ `analyses.faces_skipped` (ຄ່າເລີ່ມຕົ້ນ 0, ≥ 0) ຕື່ມຈາກຈຳນວນກວດພົບກ່ອນຈຳກັດໃນ `analyze()` ແລະ ຄືນໃນ `AnalysisOut`; `architecture.md` §4.3/§4.4/§5 ອັບເດດ; dev DB ທີ່ມີຢູ່ຖືກແກ້ໃນທີ່ (`ALTER TABLE`, ບໍ່ເສຍຂໍ້ມູນ). Frontend — `Analysis.faces_skipped`; `AnalyzeView` ສະແດງ "N face(s) skipped because the 50-face limit was reached." ການທົດສອບຈຳກັດຝັ່ງ backend ຢືນຢັນ `faces_skipped == 1`; 1 ການທົດສອບ frontend ໃໝ່. 139 backend + 63 frontend, ruff/lint/build ຜ່ານ.

**ທາງອອກໄລຍະທີ 8:** US-001 … US-004, US-009, US-010 ຜ່ານດ້ວຍມື.
**ການທົບທວນໄລຍະທີ 8 (2026-12-10): PASS.** FR-001/002/004/006/007/013/014, US-001..004/009/010 ແລະ E-02 ຖືກກວດສອບ; ສະຖານະໂຫຼດ NFR-001 ແລະ ການຂະຫຍາຍຕາມສັດສ່ວນ NFR-007 (viewBox) ພ້ອມແລ້ວ — ການກວດການກົງກັນໃນບຣາວເຊີເລື່ອນໄປ T-065. 139 ການທົດສອບ backend + ruff, 63 ການທົດສອບ frontend, lint ແລະ build `vue-tsc`/Vite ຜ່ານ. ໝາຍເຫດ: rect ຂອງ overlay ຕອບສະໜອງສະເພາະເສັ້ນຂອບ (`fill: none` + `pointer-events: auto`); dialog ຍັງຖື person ທີ່ເລືອກເກົ່າຫຼັງຄົ້ນຫາໃໝ່; Cancel ຍັງເປີດໃນຂະນະບັນທຶກ (PUT ອາດຢູ່ຕໍ່ຫຼັງ dialog); ບໍ່ມີ Escape/focus trap; uploader ຍັງເກັບໄຟລ໌ຫຼັງສຳເລັດ (ວິເຄາະຊ້ຳ); ການທົດສອບ request ຄົ້ນຫາຂອງ dialog ຂາດ.

## ໄລຍະທີ 9 — UI: ປະຫວັດ ແລະ ການຕັ້ງຄ່າ
- [x] **T-056** `HistoryView` ພ້ອມລາຍການແບ່ງໜ້າ (ຮູບຫຍໍ້, ວັນທີ, ຈຳນວນໜ້າ). [FR-015, US-011]
  ສຳເລັດເມື່ອ: ໃໝ່ສຸດກ່ອນ.
  ສຳເລັດ (2026-12-10): `api/analyses.ts` `listAnalyses` (page/page_size); analyses store `load()`; `HistoryView` ລາຍການການວິເຄາະຕາມລຳດັບ API (ໃໝ່ສຸດກ່ອນ) ພ້ອມຮູບຫຍໍ້, ວັນທີ/ເວລາ `Intl` en-GB ແລະ ຈຳນວນໜ້າ, ລິ້ງໄປ `/analyses/:id`, ການແບ່ງໜ້າ, ສະຖານະ loading/empty/error. ການທົດສອບ route ຂອງ App stub `GET /analyses`. 3 ການທົດສອບ; 66 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-057** `AnalysisDetailView` ນຳໃຊ້ overlay ແລະ ລາຍການຄືນ; ລຶບພ້ອມການຢືນຢັນ. [FR-016, FR-017, US-011, US-012]
  ສຳເລັດເມື່ອ: ການວິເຄາະທີ່ເປີດຄືນເບິ່ງຄືກັບຜົນເດີມ.
  ສຳເລັດ (2026-12-10): `api/analyses.ts` `getAnalysis`/`deleteAnalysis`; `AnalysisDetailView` ໂຫຼດ `GET /analyses/{id}`, ສະແດງ `FaceOverlay` + `FaceList` ດຽວກັນ (ລວມ hover/selection/assign, ການປ່ຽນປ້າຍຄົງຢູ່ຜ່ານ `PUT .../label`), ສະແດງໝາຍເຫດການຕັດ ແລະ ບໍ່ມີໜ້າ; ລຶບຜ່ານ `ConfirmDialog` → `DELETE` → ກັບໄປ `/history` ພ້ອມແຈ້ງເຕືອນ; ສະຖານະບໍ່ພົບ. ການທົດສອບ route ຂອງ App stub request ລາຍລະອຽດ. 5 ການທົດສອບ; 71 ການທົດສອບ frontend, lint/build ຜ່ານ.
- [x] **T-058** `SettingsView` ພ້ອມ slider/ຊ່ອງຕົວເລກຂອງຂີດຈຳກັດ, ການກວດສອບ ແລະ ຄຳອະທິບາຍການແລກປ່ຽນ. [FR-018, US-013]
  ສຳເລັດເມື່ອ: ຄ່າບໍ່ຖືກຕ້ອງຖືກປະຕິເສດ; ຄ່າຖືກຕ້ອງຄົງຢູ່.
  ສຳເລັດ (2026-12-10): `SettingsView` ໂຫຼດ settings (store), slider ຂີດຈຳກັດ + ຊ່ອງຕົວເລກຊິງກັນ, ການກວດຝັ່ງ client 0.00–1.00 (ນອກຊ່ວງ → error, ບໍ່ສົ່ງ request), `PUT /settings` ຕອນບັນທຶກພ້ອມແຈ້ງເຕືອນສຳເລັດ, ຄຳອະທິບາຍການແລກປ່ຽນ false-match/ການພາດ ແລະ ວ່າການວິເຄາະເກົ່າຍັງຄົງຂີດຈຳກັດຂອງຕົນ; ສະແດງຂີດຈຳກັດການອັບໂຫຼດ/ໜ້າແບບອ່ານຢ່າງດຽວ. ການທົດສອບ route ຂອງ App stub `GET /settings`. 4 ການທົດສອບ; 75 ການທົດສອບ frontend, lint/build ຜ່ານ.

**ທາງອອກໄລຍະທີ 9:** US-011 … US-013 ຜ່ານດ້ວຍມື. **Frontend MVP ສຳເລັດ.**
**ການທົບທວນໄລຍະທີ 9 (2026-12-10): PASS.** FR-015..FR-018 ແລະ US-011..US-013 ຖືກກວດສອບ; 76 ການທົດສອບ frontend, lint ແລະ build `vue-tsc`/Vite ຜ່ານ; backend ບໍ່ປ່ຽນ (139 ການທົດສອບ + ruff). ພົບ ແລະ ແກ້ສອງຂໍ້ບົກພ່ອງລະຫວ່າງການທົບທວນ: ຊ່ອງຂີດຈຳກັດຫວ່າງຖືກແປງເປັນ `0.00` (ຕອນນີ້ຖືກປະຕິເສດວ່າບໍ່ຖືກຕ້ອງ, ມີການທົດສອບເພີ່ມ); timestamp UTC ແບບ naive ຖືກຕີຄວາມເປັນເວລາທ້ອງຖິ່ນໃນ History/Detail (ຕອນນີ້ອ່ານເປັນ UTC, ການທົດສອບໃຊ້ຄວາມຄາດຫວັງທີ່ບໍ່ຂຶ້ນກັບເຂດເວລາ). ໝາຍເຫດນ້ອຍທີ່ເຫຼືອ: error ແລະ empty state ສະແດງທັງສອງເມື່ອໂຫຼດປະຫວັດລົ້ມເຫຼວ; `deleting` ບໍ່ເຄີຍປິດ dialog ລຶບ; ໝາຍເຫດການຕັດໃນ detail ບອກ "face limit" ໃນຂະນະທີ່ Analyze ບອກຊື່ຂີດຈຳກັດ.

## ໄລຍະທີ 10 — ການປະເມີນຜົນ, ການເຮັດໃຫ້ແຂງແກ່ນ, ເອກະສານ
- [x] **T-059** ສ້າງຊຸດປະເມີນຜົນໃນ `eval/`: ຄົນທີ່ລົງທະບຽນ (3–5 ຮູບອ້າງອິງຕໍ່ຄົນ), ຮູບທົດສອບທີ່ຮູ້ຕົວຕົນ (ໜ້າຊື່, ຂ້າງ, ໃສ່ແວ່ນ, ຮູບໝູ່), ບວກຮູບຂອງຄົນທີ່ **ບໍ່** ໄດ້ລົງທະບຽນ. ບັນທຶກແຫຼ່ງທີ່ມາ ແລະ ອາະສິດໃນ `eval/README.md`. [NFR-002, NFR-005]
  ສຳເລັດເມື່ອ: ໄຟລ໌ ground-truth ລາຍຊື່ຕົວຕົນຂອງທຸກໜ້າທົດສອບ.
  ສຳເລັດ (2026-12-10): ຊຸດຈາກ Wikimedia Commons — 3 ຕົວຕົນທີ່ລົງທະບຽນ (Obama, Biden, Merkel) × 3 ຮູບອ້າງອິງ; ຮູບທົດສອບ 6 ຮູບ (ໜ້າຊື່, ໃສ່ແວ່ນກັນແດດ, ມຸມສາມສ່ວນສີ່, ກຸ່ມ 2 ໜ້າ, Trump ແລະ Putin ບໍ່ໄດ້ລົງທະບຽນ). `eval/ground_truth.json` v1 ລາຍຊື່ `gallery`, `test_images` ແລະໜ້າ `__unknown__`; `eval/README.md` ບັນທຶກໜ້າແຫຼ່ງ, ຜູ້ຂຽນ ແລະ ອາະສິດຂອງທຸກໄຟລ໌ (ລວມຮູບຕັດທີ່ຜະລິດ ແລະ ຜູ້ສະໝັກທີ່ບໍ່ໄດ້ໃຊ້). ການກວດດ້ວຍ `buffalo_s`: ຮູບອ້າງອິງທັງ 9 ຮູບໃຫ້ 1 ໜ້າທັງໝົດ; ຮູບທົດສອບໃຫ້ 1/1/1/2/1/1, ກົງກັບ ground truth. ຂໍ້ມູນຍັງຖືກ git-ignore.
- [x] **T-060** ຂຽນ `scripts/evaluate.py` ເພື່ອຄິດໄລ່ detection recall, ຄວາມແມ່ນຍຳ rank-1, ອັດຕາ false-accept ແລະ false-reject, ແລະ ການກວາດຄ່າຂີດຈຳກັດ. [NFR-002]
  ສຳເລັດເມື່ອ: ຜົນຖືກບັນທຶກໃນ `eval/results/`.
  ສຳເລັດ (2026-12-10): `backend/scripts/evaluate.py` (argparse `--threshold`, `--model`) ສ້າງ embedding ສຳລັບຄັງຮູບ, ກວດຮູບທົດສອບ, ຈັດກຸ່ມການຄາດຄະເນຕໍ່ຮູບ ແລະ ຂຽນ `eval/results/t060_evaluation.txt` + `t060_threshold_sweep.csv` (0.30–0.75 ຂັ້ນ 0.05). ຜົນ: detection recall 1.000 (7/7); ທີ່ 0.45 rank-1 0.800, false accept 0, false reject 1 (Biden ໃສ່ແວ່ນກັນແດດ, 0.422), ປ້າຍຜິດ 0; ການກວາດຄ່າສົມບູນ (1.000) ທີ່ 0.30–0.40. ຂໍ້ຄວນລະວັງທີ່ບັນທຶກ: ມີພຽງ 7 ໜ້າ (5 ລົງທະບຽນ, 2 ບໍ່ຮູ້ຈັກ), ດັ່ງນັ້ນອັດຕາເປັນພຽງຕົວຊີ້ບອກ. ruff ສະອາດ.
- [x] **T-061** ເລືອກຂີດຈຳກັດເລີ່ມຕົ້ນຈາກການກວາດຄ່າ ແລະ ອັບເດດຄ່າ seed. [Q-03]
  ສຳເລັດເມື່ອ: ຄ່າທີ່ເລືອກ ແລະ ເຫດຜົນຖືກບັນທຶກ.
  ສຳເລັດ (2026-12-10): ປ່ຽນຄ່າເລີ່ມຕົ້ນ 0.45 → **0.40** — ຂີດຈຳກັດສູງສຸດທີ່ທົດສອບແລ້ວທີ່ມີຂໍ້ຜິດພາດສູນເທິງຊຸດ T-059 (rank-1 1.000, false accept 0, false reject 0); 0.45 ປະຕິເສດ Biden ທີ່ໃສ່ແວ່ນກັນແດດແລ້ວ (0.422). ນຳໃຊ້ກັບ seed ຂອງ `init_db` ແລະ ຄ່າສຳຮອງທັງສອງ; `architecture.md` §5.2 ແລະ Q-03 ອັບເດດ; ແຖວການຕັ້ງຄ່າໃນ dev DB ຖືກຕັ້ງເປັນ 0.40; ຫຼັກຖານ ແລະ ເຫດຜົນໃນ `eval/results/t061_threshold_choice.txt`. 139 ການທົດສອບ backend + ruff ຜ່ານ.
- [x] **T-062** ກວດປະສິດທິພາບເທິງຮູບ 1, 5, 20 ໜ້າ. [NFR-001]
  ສຳເລັດເມື່ອ: ທັງໝົດ ≤ 10 s, ຫຼື ບັນທຶກຜົນ ແລະ ການບັນເທົາຜົນກະທົບ.
  ສຳເລັດ (2026-12-10): `backend/scripts/t062_performance.py` — ໂມເຊກ 4000×3000 (12 MP), `buffalo_s` ຈິງ, 3 ການລັນ `POST /analyses` ຕໍ່ຮູບ. ຄ່າມັດທະຍົມ end-to-end: 871 ms (1 ໜ້າ), 781 ms (5), 1303 ms (20); ສູງສຸດ 1499 ms. ຕ່ຳກວ່າ 10 s ຫຼາຍ; inference ຝັ່ງເຊີບເວີ 464–984 ms. ຫຼັກຖານໃນ `eval/results/t062_performance.txt` ພ້ອມການປຽບທຽບ engine-only ຂອງ T-008.
- [x] **T-063** ການກວດດ້ານຄວາມປອດໄພ ແລະ ຄວາມແຂງແກ່ນ: pixel ໃຫຍ່ເກີນ, ນາມສະກຸນຜິດ, ຊື່ເສັ້ນທາງ, CORS, ການອັບໂຫຼດພ້ອມກັນ. [NFR-006, E-15]
  ສຳເລັດເມື່ອ: ລາຍການກວດແບບຄູ່ມືຖືກໝາຍ.
  ສຳເລັດ (2026-12-10): `backend/scripts/t063_security_check.py` ເລີ່ມເຊີບເວີ Uvicorn ຊົ່ວຄາວ ແລະ ກວດ: ຮູບ 64 MP → 422 `IMAGE_TOO_LARGE_PIXELS`; ໄຟລ໌ຂໍ້ຄວາມທີ່ປ່ຽນຊື່ເປັນ `.jpg` → 415 `UNSUPPORTED_MEDIA`; ເສັ້ນທາງ traversal ໃນ `/media` → 404; CORS ອະນຸຍາດ `http://localhost:5173`, ບໍ່ມີສຳລັບ origin ຕ່າງປະເທດ; ການອັບໂຫຼດພ້ອມກັນສອງອັນ → 201/201, id ຕ່າງກັນ, ບັນທຶກທັງສອງ. ໂມດູນ pytest ທີ່ກ່ຽວກັບຄວາມປອດໄພຜ່ານ (39 ການທົດສອບ). ລາຍການກວດຖືກບັນທຶກໃນ `eval/results/t063_security_checklist.txt`; ຂໍ້ຈຳກັດທີ່ຍອມຮັບໄດ້ຖືກບັນທຶກ (ການອັບໂຫຼດຮູບອ້າງອິງບໍ່ມີຂີດຈຳກັດ MB).
- [x] **T-064** ລັນ `cleanup_orphans.py` ຫຼັງການທົດສອບຄວາມລົ້ມເຫຼວເພື່ອຢືນຢັນວ່າບໍ່ມີ orphan. [NFR-010]
  ສຳເລັດເມື່ອ: ລາຍງານ orphan ສູນ.
  ສຳເລັດ (2026-12-10): ເພີ່ມ `backend/scripts/cleanup_orphans.py` (ລາຍງານ + `--delete` ທາງເລືອກສຳລັບໄຟລ໌ orphan) ແລະ `t064_orphan_check.py`. ການທົດສອບຄວາມລົ້ມເຫຼວ 3 ອັນລັນດ້ວຍ basetemp ທີ່ຄົງຢູ່; `cleanup_orphans.py` ລາຍງານ 0 ຂາດ / 0 orphan ສຳລັບແຕ່ລະຄູ່ DB/storage ທັງ 3, ແລະ ການທົດສອບ sanity ຂອງ checker ກວດພົບ orphan ທີ່ປູກໄວ້ (exit 1). ຫຼັກຖານ: `eval/results/t064_orphan_check.txt`. ການຄົ້ນພົບແຍກ: dev DB ຫວ່າງໃນຂະນະທີ່ `backend/storage` ມີ 16 ຮູບຕັດ/ຮູບຫຍໍ້ອ້າງອິງທີ່ບໍ່ຖືກອ້າງເຖິງ; ດ້ວຍການອະນຸມັດຈາກຜູ້ເປັນເຈົ້າຂອງໂຄງການ ພວກມັນຖືກລຶບຜ່ານ `cleanup_orphans.py --delete`, ແລະ ການລັນຄືນລາຍງານ 0 ຂາດ / 0 orphan.
- [x] **T-065** ການກວດໃນບຣາວເຊີ Chrome, Edge, Firefox ທີ່ ≥ 1024 px. [NFR-007]
  ສຳເລັດເມື່ອ: ທຸກເລື່ອງຜ່ານໃນແຕ່ລະບຣາວເຊີ.
  ສຳເລັດ (2026-12-10): ອັດຕະໂນມັດດ້ວຍ Playwright — 14 ສະຖານະການ UI × Chromium 159 / Edge 158 / Firefox 159 = **42/42 ຜ່ານ**, ທີ່ 1366×900 ບວກການກວດ resize/layout 1024×768. ຫຼັກຖານ: `eval/results/t065_browser_check.txt` ແລະ `t065_playwright.json`; ຊຸດ `frontend/e2e/browser-check.spec.ts`, ລັນດ້ວຍ `npm run test:e2e`. Chrome ບໍ່ໄດ້ຕິດຕັ້ງ, ດັ່ງນັ້ນ build Chromium ຂອງ Playwright ເປັນຕົວແທນ Chrome (ບັນທຶກເປັນຂໍ້ຄວນລະວັງ); Edge ໃຊ້ channel ຂອງລະບົບ. ພົບ ແລະ ແກ້ສອງຂໍ້ບົກພ່ອງ: `PersonDetailView` unmount ຕອນ refresh ແລະ ເຊື່ອງຜົນຕໍ່ໄຟລ໌ຂອງ uploader; min/max ພື້ນເມືອງຂອງຟອມ Settings ບລັອກຂໍ້ຄວາມການກວດສອບແບບກຳນົດເອງ. 76 ການທົດສອບຫົວໜ່ວຍ frontend, lint ແລະ build ຜ່ານ.
- [x] **T-066** ລັນຜ່ານທຸກເງື່ອນໄຂການຍອມຮັບໃນ `requirements.md` §4 ແລະ ບັນທຶກຜ່ານ/ຕົກ.
  ສຳເລັດເມື່ອ: ເງື່ອນໄຂ **Must** ທັງໝົດຜ່ານ.
  ສຳເລັດ (2026-12-10): ທຸກເງື່ອນໄຂ US-001..US-013 PASS; ບັນທຶກໃນ `eval/results/t066_acceptance.txt` ພ້ອມຫຼັກຖານແຕ່ລະຂໍ້ (139 ການທົດສອບ backend, 76 ການທົດສອບ Vitest, 42 ການກວດ Playwright, ການລັນໂມເດລຈິງ T-037/T-060/T-062). ບໍ່ມີເງື່ອນໄຂໃດຖືກປະໄວ້ເປັນຊ່ອງຫວ່າງແບບຄູ່ມື; ບັນທຶກຂໍ້ຄວນລະວັງ Chrome (ໃຊ້ Chromium ແທນ).
- [x] **T-067** ເຮັດ README ໃຫ້ສຳເລັດ: ການຕິດຕັ້ງໃນ ≤ 5 ຄຳສັ່ງ, ໝາຍເຫດການດາວໂຫຼດໂມເດລ, ໝາຍເຫດ worker ດຽວ, ຂໍ້ຈຳກັດ (E-03, E-13, E-14), ປະກາດດ້ານຈັນຍາບັນ. [NFR-005, NFR-008]
  ສຳເລັດເມື່ອ: ເຄື່ອງທີ່ສະອາດເຮັດຕາມໄດ້ສຳເລັດ.
  ສຳເລັດ (2026-12-10): ຂຽນ README ໃໝ່ — quick start 5 ຄຳສັ່ງສຳລັບ Windows ແລະ macOS/Linux, ການດາວໂຫຼດ/ແຄຊໂມເດລຄັ້ງທຳອິດ, ເຫດຜົນ worker ດຽວ, ຕາຕະລາງການຕັ້ງຄ່າ, ການທົດສອບ, ສະຫຼຸບການປະເມີນຜົນ, ຂໍ້ຈຳກັດ (E-02/E-03/E-07/E-12/E-13/E-14 + ຊ່ອງຫວ່າງຂະໜາດຮູບອ້າງອິງ + localhost/ບໍ່ມີ auth), ປະກາດດ້ານຈັນຍາບັນ. ກວດສອບເທິງສຳເນົາໃໝ່ທີ່ບໍ່ມີ `.venv`/`node_modules`/storage/data: venv backend + requirements (insightface ຖືກ build) → health `model_ready` → frontend ຖືກໃຫ້ບໍລິການ; 139 backend + 76 frontend ແລະ build ຜ່ານ. ຫຼັກຖານ `eval/results/t067_clean_setup.txt`.
- [x] **T-068** ກະກຽມບົດສາທິດ ແລະ ຮູບໜ້າຈໍສຳລັບລາຍງານການສຶກສາ.
  ສຳເລັດເມື່ອ: ການສາທິດລັນໄດ້ end-to-end ໂດຍບໍ່ມີຂໍ້ຜິດພາດ.
  ສຳເລັດ (2026-12-10): `docs/demo.md` — ການທົບທວນ 14 ຂັ້ນພ້ອມຜົນທີ່ຄາດວ່າ, ຮູບໜ້າຈໍ ແລະ ຈຸດທີ່ຈະເວົ້າ; `frontend/e2e/demo.spec.ts` ລັນການສາທິດ ແລະ ບັນທຶກ 10 ຮູບໜ້າຈໍໃນ `eval/screenshots/` (git-ignored, Chromium ເທົ່ານັ້ນ). ການສາທິດຜ່ານ (10.5 s); ຮູບໜ້າຈໍຖືກກວດ (ຜົນກຸ່ມພ້ອມກອບ/ປ້າຍ; Unknown → ການຕິດປ້າຍເປັນບຸກຄົນໃໝ່).

**ທາງອອກໄລຍະທີ 10 = MVP Definition of Done** (`requirements.md` §6.3).
**ການທົບທວນໄລຍະທີ 10 (2026-12-10): PASS.** T-059..T-068 ສຳເລັດ; ຂໍ້ 1–4 ຂອງ MVP DoD ບັນລຸ (ເງື່ອນໄຂ Must ທັງໝົດຜ່ານ, NFR-001/004/005/010 ກວດສອບແລ້ວ, ບັນທຶກຄ່າ metric ການປະເມີນຜົນ, README ກວດເທິງສຳເນົາໃໝ່). ກວດຄືນແລ້ວ: 139 ການທົດສອບ backend + ruff, 76 ການທົດສອບ frontend + lint/build, 43 ການກວດ Playwright ຜ່ານ / 2 ຂ້າມ (demo ໃນ Edge/Firefox). ແກ້ໃນລະຫວ່າງການທົບທວນ: ການລັນ demo ຂຽນທັບໄຟລ໌ຫຼັກຖານ JSON ຂອງ T-065 (ຕອນນີ້ demo ລັນ `--reporter=list` ແລະ ສະເພາະ Chromium; ລາຍງານເຕັມຖືກສ້າງຄືນ). ໝາຍເຫດທີ່ສືບຕໍ່: ຊຸດປະເມີນຜົນມີ 7 ໜ້າ ດັ່ງນັ້ນອັດຕາ/ຂີດຈຳກັດເປັນພຽງຕົວຊີ້ບອກ; ການອັບໂຫຼດຮູບອ້າງອິງບໍ່ມີຂີດຈຳກັດ MB; Chrome ຖືກແທນດ້ວຍ Playwright Chromium; ໂຟນເດີສຳເນົາສະອາດຊົ່ວຄາວຍັງຢູ່ໃນ `%TEMP%`.

---

## ໄລຍະທີ 11 — ການວິເຄາະວິດີໂອ (ວຽກຫຼັງ MVP)

**ໝາຍເຫດ:** ໄລຍະນີ້ຖືກເພີ່ມຫຼັງ MVP ສຳເລັດ (2026-12-11). ຜົນອອກເປັນສະຫຼຸບຕໍ່ບຸກຄົນເທົ່ານັ້ນ — ບໍ່ມີກອບເທິງວິດີໂອ, ບໍ່ມີ tracking, ບໍ່ສົ່ງອອກວິດີໂອທີ່ຕິດປ້າຍ, ບໍ່ຈັດການສຽງ.

- [x] **T-070** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບສຳລັບວິດີໂອ: FR-019 (ອັບໂຫຼດວິດີໂອ ≤ 30 s), FR-020 (ການສຸ່ມຕົວຢ່າງ 1 fps ແລະ ການຈັບຄູ່), FR-021 (ສະຫຼຸບຕໍ່ບຸກຄົນ), NFR-013 (ເວລາຕອບສະໜອງ), E-18..E-22 (ຍາວເກີນ, ໂຄເດັກບໍ່ຮອງຮັບ, ບໍ່ມີໜ້າ, ສຽງ, ບຸກຄົນຖືກລຶບ), AD-14, AD-15; ອັບເດດ `architecture.md` §3, §4, §5.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງກັນ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-11): `requirements.md` — §2.5 (FR-019..FR-021), NFR-013, A-11, E-18..E-22, US-014 ແລະ §6.4; `architecture.md` — ຂະບວນການ §1.2.1, AD-14/AD-15, ອົງປະກອບ, ໂຄງສ້າງໂຟນເດີ, API #16–#19, ຮູບຮ່າງຄຳຕອບ, ER ແລະ ຕາຕະລາງ `video_analyses`/`video_people`, storage, ຄວາມສ່ຽງ. ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-071** ບໍລິການ decode ແລະ ສຸ່ມຕົວຢ່າງວິດີໂອ: OpenCV (`opencv-python-headless`, ຕ້ອງອະນຸມັດ), ກວດຄວາມຍາວ ≤ 30 s ແລະ ປະເພດ, ສຸ່ມ 1 fps (`VISAGE_VIDEO_SAMPLE_FPS`), ຂີດຈຳກັດ `VISAGE_MAX_VIDEO_MB`, ບັນທຶກວິດີໂອ ແລະ crop; ອັບເດດ `.env.example`. [FR-019, FR-020, NFR-006]
  ສຳເລັດເມື່ອ: ກໍລະນີຮັບ/ປະຕິເສດ, ຈຳນວນ frame ທີ່ສຸ່ມ ແລະ ເສັ້ນທາງ storage ຖືກທົດສອບດ້ວຍຄລິບທີ່ສ້າງໃນ test.
  ສຳເລັດ (2026-12-11): ຕິດຕັ້ງ `opencv-python-headless` 4.14.0.94 (`pip check` ສະອາດ) ແລະ ເພີ່ມໃນ `requirements.txt`; `services/video_service.py` — `probe_video()` (fps/ຂະໜາດ/ຈຳນວນ frame/ຄວາມຍາວ, ປະຕິເສດ > 30 s ດ້ວຍ `VIDEO_TOO_LONG` ແລະ ໄຟລ໌ຖອດບໍ່ໄດ້ດ້ວຍ `UNSUPPORTED_MEDIA`), `iter_sample_frames()` (1 fps, RGB, ດ້ານຍາວ ≤1600 px), `check_video_size()`; `StorageService.save_video/save_video_poster/save_video_crop` (`videos/`, `thumbs/va_`, `thumbs/v_`); config ແລະ `.env.example` ມີ `VISAGE_MAX_VIDEO_MB`, `VISAGE_MAX_VIDEO_SECONDS`, `VISAGE_VIDEO_SAMPLE_FPS`; `VideoTooLongError` ເພີ່ມໃນ errors. ການທົດສອບໃໝ່ 13 ອັນ (ຄລິບ mp4v ສ້າງໃນ test) — ທັງໝົດ 152 ຜ່ານ; ruff ສະອາດ.
- [x] **T-072** ຕາຕະລາງ `video_analyses`/`video_people` ແລະ API: `POST /video-analyses`, `GET /{id}`, `GET` (ແບ່ງໜ້າ), `DELETE`; ໃຊ້ `GalleryIndex` ແລະຂີດຈຳກັດຄືນ; ລວມຄະແນນຕໍ່ບຸກຄົນ (frames_seen, best_similarity, ໄລຍະເວລາ); ຂໍ້ຜິດພາດ 422 `VIDEO_TOO_LONG`, 415 `UNSUPPORTED_MEDIA`. [FR-020, FR-021, NFR-011]
  ສຳເລັດເມື່ອ: ການທົດສອບດ້ວຍເຄື່ອງຈັກປອມຜ່ານ; ບໍ່ມີແຖວຕໍ່ frame; ຄັງຮູບ ແລະ ຂີດຈຳກັດຖືກໃຊ້ຄືນ.
  ສຳເລັດ (2026-12-11): `models/video.py` (`VideoAnalysis`, `VideoPerson` ພ້ອມ FK cascade/SET NULL, ລົງທະບຽນໃນ `models/__init__.py`); `schemas/video.py`; `services/video_analysis_service.py` — ກວດຂະໜາດ/ຄວາມຍາວ, ສຸ່ມ frame, ກວດ + ຈັບຄູ່ຕໍ່ frame, ລວມຕໍ່ບຸກຄົນ (frames_seen, best_similarity, first/last_seen_ms, crop), ກຸ່ມ Unknown ໜຶ່ງແຖວ, ບັນທຶກ video/poster/crops + ແຖວໃນທຸລະກຳດຽວພ້ອມ cleanup; `api/v1/videos.py` (`POST`/`GET list`/`GET id`/`DELETE`) ເຊື່ອມໃນ router. 9 ການທົດສອບໃໝ່ (`tests/api/test_videos.py`: ສະຫຼຸບບຸກຄົນ, list/detail, ຄັງຫວ່າງ, 0 ໜ້າ, ຍາວເກີນ, ໃຫຍ່ເກີນ, ຖອດບໍ່ໄດ້, ລຶບ, ລຶບບຸກຄົນ → person null); ທັງໝົດ 161 ຜ່ານ; ruff ສະອາດ.
- [x] **T-073** ໜ້າ UI ວິດີໂອ: type + api module + store; route `/video` ແລະ nav "ວິດີໂອ"; ອັບໂຫຼດ (ກວດປະເພດ/ຂະໜາດຝັ່ງ client) → ສະຖານະ loading → ເຄື່ອງຫຼິ້ນ HTML5 + ລາຍການບຸກຄົນ (ຊື່, frames seen, ຄະແນນດີທີ່ສຸດ, ໄລຍະເວລາ, ຮູບ crop, Unknown). [FR-021, NFR-007]
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-11): `types/video.ts` (barrel export), `api/videos.ts`, `stores/videos.ts`; `components/VideoUploader.vue` (MP4/WebM/MOV, ຂີດຈຳກັດ 100 MB, drag-drop, loading, ຂໍ້ຜິດພາດຈາກ API); `views/VideoView.vue` (ເຄື່ອງຫຼິ້ນ `<video>`, ລາຍການບຸກຄົນ ຊື່/`frames_seen`/ຄະແນນ/ໄລຍະເວລາ/crop, ກຸ່ມ "ບໍ່ຮູ້ຈັກ", ສະຖານະບໍ່ພົບໜ້າ, ລາຍການວິດີໂອກ່ອນໜ້າ); route `/video` ແລະ nav "ວິດີໂອ" (ລຳດັບທີ 3); `http.ts` ເພີ່ມ `VIDEO_TOO_LONG` ແລະ ປັບຂໍ້ຄວາມ `UNSUPPORTED_MEDIA` ໃຫ້ທົ່ວໄປ. 7 ການທົດສອບໃໝ່ (App route, uploader 3, view 3); 93 ການທົດສອບ frontend ຜ່ານ; lint ແລະ build ສະອາດ.
- [x] **T-074** ກວດດ້ວຍໂມເດລຈິງ ແລະ ບັນທຶກຫຼັກຖານ: `backend/scripts/t074_video_check.py` ສ້າງຄລິບ ~10 s ຈາກຮູບໃນ `eval/data/` (ບໍ່ຕ້ອງອາະສິດໃໝ່), ລັນ `buffalo_s` ຈິງ, ບັນທຶກບຸກຄົນ/ຄະແນນ/ເວລາ → `eval/results/t074_video_check.txt`; ພາກ README ແລະ ຂໍ້ຈຳກັດ. [NFR-001, NFR-013]
  ສຳເລັດເມື່ອ: ຜົນກົງກັບຕົວຕົນທີ່ຮູ້ຈັກ, ຫຼັກຖານຖືກບັນທຶກ ແລະ ການທົບທວນໄລຍະທີ 11 ສຳເລັດ.
  ສຳເລັດ (2026-12-11): ຄລິບ 9 s (960×720, 10 fps; Obama 3 s, Biden 3 s, Trump 3 s) ສ້າງຈາກ `eval/data/`; ລົງທະບຽນ 3 ຄົນ × 3 ຮູບ ຜ່ານ API ແລະ ວິເຄາະດ້ວຍ `buffalo_s` ຈິງ → `eval/results/t074_video_check.txt`: 9 frame; Obama 3/9 (0.5675), Biden 3/9 (0.4322), Unknown 3/9 (0.1505); ບໍ່ມີ false match ກັບ Merkel; inference 1188 ms, wall 1721 ms; ທັງ 6 ການກວດ PASS. README ເພີ່ມພາກ ວິດີໂອ, ຕົວແປ config ແລະ ຂໍ້ຈຳກັດ.

**ການທົບທວນໄລຍະທີ 11 (2026-12-11): PASS.** T-070..T-074 ສຳເລັດ: ອັບໂຫຼດ, ສຸ່ມ 1 fps, ວິເຄາະ, ສະຫຼຸບຕໍ່ບຸກຄົນ ແລະ ລຶບວິດີໂອ ໄດ້ຕາມ FR-019..FR-021; NFR-013 ຜ່ານ (9 frame 1.7 s ໃນການທົດສອບຈິງ). ກວດຄືນ: 161 ການທົດສອບ backend + ruff, 93 ການທົດສອບ frontend + lint/build. ຂໍ້ຈຳກັດ: 1 fps ອາດພາດການປາກົດຕົວສັ້ນ; ບໍ່ມີກອບ/tracking ເທິງວິດີໂອ; ສຽງຖືກລະເວັ້ນ; ວິດີໂອ ≤ 30 s ແລະ ≤ 100 MB. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 11:** ອັບໂຫຼດວິດີໂອ ≤30 s ແລ້ວໄດ້ລາຍຊື່ບຸກຄົນທີ່ຮູ້ຈັກພ້ອມຈຳນວນ frame ແລະ ໄລຍະເວລາ; ການຈັບຄູ່ໃຊ້ຄັງຮູບ ແລະ ຂີດຈຳກັດດຽວກັນ; ບໍ່ມີກອບ/tracking/ວິດີໂອຕິດປ້າຍ.

---

## ໄລຍະທີ 12 — ກ້ອງສົດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ກ້ອງ Reolink E1 Pro ຢູ່ LAN ດຽວກັນ; ວິດີໂອສົດສົ່ງຜ່ານ backend ເປັນ MJPEG; ການຮັບຮູ້ແລ່ນເທິງ frame ຫຼ້າສຸດຕາມໄລຍະ (ຄ່າເລີ່ມຕົ້ນ 1 s); ບໍ່ເກັບຮູບໃບໜ້າ ແລະ Unknown ບໍ່ຖືກບັນທຶກ.

- [x] **T-075** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບສຳລັບ session ກ້ອງສົດ: FR-022 (ເລີ່ມ/ຢຸດ + ວິດີໂອສົດ), FR-023 (ຮັບຮູ້ຕາມໄລຍະ + ລາຍຊື່ສົດ), FR-024 (ບັນທຶກໜຶ່ງແຖວຕໍ່ຄົນ, Unknown ບໍ່ບັນທຶກ), FR-025 (pan/tilt ຜ່ານ ONVIF), NFR-014, A-12, E-23..E-28, US-015, §6.5; AD-16..AD-18; ອັບເດດ `architecture.md` §1.2.2, §2, §3, §4, §5, §6, §7.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງກັນ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-12): ກວດກ້ອງຈິງແລ້ວ — RTSP sub 896×512@10 fps, main 2880×1616@20 fps; ONVIF ມີ PTZ service, `ContinuousMove`/`Stop` ເຮັດວຽກ (ຢືນຢັນດ້ວຍຄວາມຕ່າງຂອງ frame), ບໍ່ມີ home/position; ຂໍ້ມູນກ້ອງຢູ່ `backend/.env`. `requirements.md` ແລະ `architecture.md` ອັບເດດ; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-076** ບໍລິການກ້ອງ: ເປີດ/ອ່ານ RTSP sub stream ດ້ວຍ OpenCV, buffer frame ສຳລັບ MJPEG, ເຊື່ອມຕໍ່ຄືນ, ONVIF PTZ (`ContinuousMove`/`Stop`, WS-Security ດ້ວຍ `httpx`/`hashlib`), ຕັ້ງຄ່າ `VISAGE_CAMERA_*` ໃນ config ແລະ `.env.example`; ທົດສອບດ້ວຍ fake capture/httpx.
  ສຳເລັດເມື່ອ: ການເຊື່ອມຕໍ່, ການອ່ານ frame ແລະ PTZ ຖືກທົດສອບໂດຍບໍ່ຕ້ອງກ້ອງຈິງ.
  ສຳເລັດ (2026-12-12): `services/camera_service.py` — `build_rtsp_url()` (percent-encode ຄວາມລັບ), `encode_jpeg()` (ຫຍໍ້ຄວາມກວ້າງ), `CameraStream` (thread ດຽວ, RGB + JPEG, ເຊື່ອມຕໍ່ຄືນແບບ backoff, `stop()` ປ່ອຍ capture), `OnvifPtzClient` (WS-Security UsernameToken, ຄົ້ນຫາ service ຜ່ານ `GetServices`, profile ຜ່ານ `GetProfiles`, `ContinuousMove`/`Stop`, ປ້ອນ profile/URL ເພື່ອທົດສອບ); `CameraUnavailableError` (503) ໃນ errors; config ແລະ `.env.example` ມີ 9 ຕົວແປ `VISAGE_CAMERA_*`. 16 ການທົດສອບໃໝ່ (URL, JPEG, buffer/reconnect, ONVIF discovery, ທິດທາງ, stop, ຂໍ້ຜິດພາດ) + ອັບເດດ test config; ທັງໝົດ **177 ຜ່ານ**, ruff ສະອາດ. ທົດສອບກ້ອງຈິງ (ບໍ່ເຄື່ອນ PTZ): stream 896×512, JPEG ~43 KB, profile `000`, ພົບ media/ptz service ຜ່ານ ONVIF.
- [x] **T-077** ຕາຕະລາງ `camera_sessions`/`session_people`, worker ຂອງ session ແລະ API: `POST /camera/sessions`, `POST /{id}/stop`, `GET /{id}`, `GET /camera/status`, `GET /camera/stream`, `POST /camera/ptz`; upsert ໜຶ່ງແຖວຕໍ່ຄົນ, Unknown ບໍ່ບັນທຶກ, ປິດ session ຄ້າງຕອນ startup.
  ສຳເລັດເມື່ອ: ການທົດສອບ API ດ້ວຍ engine/ກ້ອງປອມຜ່ານ; ບໍ່ມີຮູບ ຫຼື ແຖວ Unknown.
  ສຳເລັດ (2026-12-12): `models/camera.py` (`CameraSession`, `SessionPerson` ພ້ອມ FK cascade/SET NULL, UNIQUE ຕໍ່ session+person); `schemas/camera.py`; `services/camera_session_service.py` (`CameraSessionManager`: ໜຶ່ງ session, ລໍ frame ສູງສຸດ 10 s, worker thread ຕາມ `VISAGE_CAMERA_DETECT_INTERVAL_SECONDS`, ໃຊ້ `GalleryIndex` + threshold ດຽວກັນ, upsert ໜຶ່ງແຖວຕໍ່ຄົນ, Unknown ນັບໃນໜ່ວຍຄວາມຈຳເທົ່ານັ້ນ, stop ສົ່ງ ONVIF `Stop` ແລະ ປ່ອຍກ້ອງ, `shutdown()`, `close_stale_sessions()`); `api/v1/camera.py` (6 endpoints) ແລະ deps/router; `main.py` ສ້າງ manager ໃນ lifespan, ປິດ session ຄ້າງຕອນ startup ແລະ shutdown ຕອນອອກ; `SessionActiveError` (409). 11 ການທົດສອບ API ໃໝ່ (recognition ໜຶ່ງແຖວ, Unknown ບໍ່ບັນທຶກ, 409, 503 ບໍ່ມີ config/frame, MJPEG, PTZ, 404, ລຶບບຸກຄົນ, stale cleanup); **188 ການທົດສອບຜ່ານ**, ruff ສະອາດ. Smoke ກ້ອງຈິງຜ່ານ API: start 201 (~6.8 s), stream MJPEG frame ~42.5 KB, stop 200 (`ended_at`), status null. ບໍ່ມີການເກັບຮູບ ຫຼື ແຖວ Unknown.
- [x] **T-078** ໜ້າ UI ກ້ອງ: `CameraView` + api/types, route `/camera` ແລະ nav "ກ້ອງ"; ເລີ່ມ/ຢຸດ, `<img>` MJPEG, ລູກສອນ pan/tilt ແບບກົດຄ້າງ, ລາຍຊື່ບຸກຄົນ + Unknown ອັບເດດທຸກໆ 2 s, ກັບມາຕິດ session ຕອນໂຫຼດໜ້າ.
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `types/camera.ts` (barrel), `api/camera.ts`; `views/CameraView.vue` — ປຸ່ມເລີ່ມ/ຢຸດ, ສະຖານະເຊື່ອມຕໍ່, `<img>` MJPEG, ລູກສອນ pan/tilt ແບບກົດຄ້າງ (pointer + ຄີບອດ), ລາຍຊື່ບຸກຄົນ (ຊື່, ຈຳນວນຄັ້ງ, ຄະແນນ, ເວລາ), ຕົວນັບ Unknown, polling 2 s, ກັບມາຕິດ session ເມື່ອໂຫຼດໜ້າ; route `/camera` ແລະ nav "ກ້ອງ"; `http.ts` ເພີ່ມຂໍ້ຄວາມ `CAMERA_UNAVAILABLE`/`SESSION_ACTIVE`. 5 ການທົດສອບໃໝ່ (`CameraView.spec.ts`); App spec ອັບເດດ (7 nav links, `/camera`). **101 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-079** ກວດກັບກ້ອງຈິງ ແລະ ບັນທຶກຫຼັກຖານ: `backend/scripts/t079_camera_check.py` (session ສັ້ນ, ຄົນທີ່ລົງທະບຽນຜ່ານກ້ອງ, ກວດ first/last seen, ການບໍ່ບັນທຶກ Unknown, PTZ ແລະ ການຢຸດ) → `eval/results/t079_camera_check.txt`; ອັບເດດ README ແລະ ທົບທວນໄລຍະທີ 12.
  ສຳເລັດເມື່ອ: NFR-014 ຜ່ານ ແລະ ການທົບທວນໄລຍະທີ 12 PASS.
  ສຳເລັດ (2026-12-12): session ຈິງ 90 s ກັບກ້ອງ (ຄົນທີ່ລົງທະບຽນຢູ່ໃນສາຍຕາ): ຮັບຮູ້ **1 ຄົນ (id 10)** 81 ຄັ້ງ (first 11:53:36 → last 11:55:10), ຄະແນນສູງສຸດ **0.676**; Unknown 13 ຄັ້ງ ແຕ່ **0 ແຖວ NULL** ໃນ DB; ບໍ່ມີໄຟລ໌ມີເດຍໃໝ່; MJPEG **10.2 fps**; stop **188 ms**; PTZ 204. ທັງ 10 ການກວດ **PASS** → `eval/results/t079_camera_check.txt` (ບັນທຶກ ID ເທົ່ານັ້ນ, ບໍ່ມີຊື່ ຫຼື ຮູບ). README ເພີ່ມພາກກ້ອງ, ຕົວແປ, ການປະເມີນ ແລະ ຂໍ້ຈຳກັດ; ຕົວແປ `VISAGE_CAMERA_PTZ_SPEED` ຖືກໃຊ້ໂດຍ `PtzIn` ແລ້ວ. ການທົບທວນໄລຍະທີ 12: **PASS**.

**ການທົບທວນໄລຍະທີ 12 (2026-12-12): PASS.** T-075..T-079 ສຳເລັດ: ໜ້າກ້ອງ, ວິດີໂອສົດ MJPEG, ການຮັບຮູ້ຕາມໄລຍະ, ບັນທຶກໜຶ່ງແຖວຕໍ່ຄົນຕໍ່ session, Unknown ແລະ ຮູບໃບໜ້າບໍ່ຖືກເກັບ, PTZ ແລະ ການຢຸດ. ກວດຄືນ: 188 ການທົດສອບ backend + ruff, 101 ການທົດສອບ frontend + lint/build; ກວດກ້ອງຈິງ **10/10 PASS** (NFR-014: 10.2 fps, ຢຸດ 188 ms, ຮັບຮູ້ ~1 s). ຂໍ້ຈຳກັດ: ໜຶ່ງ session ໃນເວລາດຽວ, LAN ດຽວ, sub stream 10 fps; ONVIF ບໍ່ມີ home/position feedback. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 12:** ກົດເລີ່ມ session ແລ້ວເຫັນວິດີໂອສົດ ແລະ ລາຍຊື່ຜູ້ທີ່ພົບ (ໜຶ່ງແຖວຕໍ່ຄົນ), ຄວບຄຸມ pan/tilt ໄດ້, ແລະ ຢຸດ session ໄດ້; Unknown ບໍ່ຖືກບັນທຶກ ແລະ ບໍ່ມີຮູບໃບໜ້າຖືກເກັບ.

---

---

## ໄລຍະທີ 13 — ຊື່ session, ປະຫວັດ, ສືບຕໍ່ ແລະ CSV (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ການສືບຕໍ່ **ເປີດ session ເດີມຄືນ** (id/ຊື່ເດີມ) ແລະ ແຖວບຸກຄົນເດີມຄົງຢູ່; CSV ສ້າງຝັ່ງ backend ແລະ ບໍ່ມີ Unknown.

- [x] **T-080** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-026..FR-029, A-13, E-29..E-33, US-016, §6.6; AD-19/AD-20, ຄໍລັມ `camera_sessions.name`, API #26–#28, ຮູບຮ່າງ, ໝາຍເຫດ ແລະ ຄວາມສ່ຽງ; ອັບເດດ `architecture.md` §1.3, §2, §4, §5, §6, §7.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງກັນ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-12): `requirements.md` ເພີ່ມ §2.7 (FR-026 ຊື່, FR-027 ປະຫວັດ, FR-028 ສືບຕໍ່ session ເດີມ, FR-029 CSV), A-13, E-29..E-33, US-016 ແລະ §6.6; `architecture.md` ເພີ່ມ AD-19 (ເປີດ session ເດີມຄືນ) ແລະ AD-20 (CSV ຝັ່ງ backend, UTF-8 + BOM), ຄໍລັມ `name` ໃນ `camera_sessions`, API #26 `GET /camera/sessions`, #27 `POST /{id}/continue`, #28 `GET /{id}/export.csv`, ຮູບຮ່າງ `CameraSessionSummary`, ໝາຍເຫດ ແລະ ຄວາມສ່ຽງຂອງ CSV; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-081** ຖານຂໍ້ມູນ ແລະ API: ເພີ່ມ `camera_sessions.name` (ALTER dev DB ໃນບ່ອນ), ຊື່ຕອນເລີ່ມ, ປະຫວັດແບ່ງໜ້າ, `POST /camera/sessions/{id}/continue`, `GET /camera/sessions/{id}/export.csv` ແລະ ການສືບຕໍ່ໃນ manager; ທົດສອບ API.
  ສຳເລັດເມື່ອ: ການທົດສອບດ້ວຍ engine/ກ້ອງປອມຜ່ານ; CSV ຖືກຕ້ອງ ແລະ ບໍ່ມີ Unknown.
  ສຳເລັດ (2026-12-12): `camera_sessions.name` (nullable) ແລະ migration ແບບ idempotent ໃນ `init_db` ສຳລັບ DB ເກົ່າ (`ALTER TABLE`; ກວດແລ້ວ column ມີ ແລະ ແຖວເກົ່າເປັນ NULL → `Session #<id>`); `start(..., name)` ຕັດຊ່ອງວ່າງ ແລະ ຕັ້ງຊື່ອັດຕະໂນມັດ, `SessionCreateIn` (≤100 → 422); `CameraSessionManager.continue_session()` ເປີດ session ເດີມຄືນ (id/ຊື່ເດີມ, `ended_at=NULL`, ແຖວເດີມຄົງຢູ່) ແລະ 409 ຖ້າມີ session active; `history()` + `GET /camera/sessions` (ແບ່ງໜ້າ, people_count); `export_csv()` + `GET /camera/sessions/{id}/export.csv` (UTF-8 + BOM, ຫົວຕາຕະລາງອັງກິດ, ບໍ່ມີ Unknown); `CameraSessionOut.name` ແລະ `CameraSessionSummary`. 7 ການທົດສອບໃໝ່ + 1 migration test; **195 ການທົດສອບ backend ຜ່ານ**, ruff ສະອາດ. ບໍ່ທົດສອບກ້ອງຈິງ (T-083).
- [x] **T-082** ໜ້າ UI: ຊ່ອງຊື່ຕອນເລີ່ມ, ປະຫວັດ session, ປຸ່ມສືບຕໍ່ ແລະ ລິ້ງດາວໂຫຼດ CSV; ທົດສອບ, lint ແລະ build.
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `types/camera.ts` ເພີ່ມ `name` ແລະ `CameraSessionSummary`; `api/camera.ts` ຮັບຊື່ຕອນເລີ່ມ, `listCameraSessions()`, `continueCameraSession()`, `cameraExportUrl()`; `CameraView.vue` ມີຊ່ອງຊື່ (≤100, placeholder), ປະຫວັດ session (ຊື່, ສະຖານະ, ເວລາ, ຈຳນວນຄົນ), ເປີດລາຍລະອຽດ, ປຸ່ມ "ສືບຕໍ່" ສຳລັບ session ທີ່ຢຸດ, ລິ້ງ CSV (live + ປະຫວັດ), ແລະ ໂຫຼດປະຫວັດຄືນຫຼັງເລີ່ມ/ຢຸດ/ສືບຕໍ່. 4 ການທົດສອບໃໝ່ (ຊື່, ປະຫວັດ + CSV, ສືບຕໍ່, ລາຍລະອຽດ) ແລະ ອັບເດດ mock; **105 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-083** ກວດກັບກ້ອງຈິງ (ຊື່, ສືບຕໍ່, CSV) ແລະ ທົບທວນໄລຍະທີ 13.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t083_camera_named_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t083_camera_named_check.py` ລັນ session ຊື່ "T-083 check" ກັບກ້ອງຈິງ: ຮັບຮູ້ 1 ຄົນ (id 10), CSV 1 ແຖວ (BOM/header ຖືກຕ້ອງ, ບໍ່ມີ Unknown), ຢຸດ 1172 ms, ສືບຕໍ່ session ເດີມໄດ້ (sightings 1→2, `first_seen` ຄົງ), ຢຸດຄັ້ງທີສອງ 1118 ms, ປະຫວັດມີ 5 session, ບໍ່ມີໄຟລ໌ໃໝ່; ທັງ 9 ການກວດ **PASS** → `eval/results/t083_camera_named_check.txt` (ບັນທຶກ ID ເທົ່ານັ້ນ, CSV ບໍ່ຖືກຂຽນລົງດິສ). README ເພີ່ມລາຍລະອຽດຊື່/ປະຫວັດ/ສືບຕໍ່/CSV ແລະ ຫຼັກຖານ. ການທົບທວນໄລຍະທີ 13: **PASS**.

**ການທົບທວນໄລຍະທີ 13 (2026-12-12): PASS.** T-080..T-083 ສຳເລັດ: ຊື່ session, ປະຫວັດ, ການສືບຕໍ່ session ເດີມ ແລະ ການສົ່ງອອກ CSV. ກວດຄືນ: 195 ການທົດສອບ backend + ruff, 105 ການທົດສອບ frontend + lint/build; ກວດກ້ອງຈິງ **9/9 PASS**. ຂໍ້ຈຳກັດ: CSV ມີຊື່ບຸກຄົນ (ຂໍ້ມູນສ່ວນຕົວ) ແລະ ຖືກດາວໂຫຼດພາຍໃນເຄື່ອງເທົ່ານັ້ນ; ບໍ່ມີການແກ້ໄຂຊື່ຫຼັງສ້າງ ຫຼື ລຶບ session. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 13:** session ມີຊື່, ເບິ່ງປະຫວັດ, ສືບຕໍ່ session ເດີມ ແລະ ດາວໂຫຼດ CSV ໄດ້.

---

---

## ໄລຍະທີ 14 — ຕັ້ງຄ່າກ້ອງ ແລະ ຄີບອດ PTZ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ການຕັ້ງຄ່າກ້ອງ (IP/user/password) ເກັບໃນ DB; password write-only. ລູກສອນ ← ↑ → ↓ ເຮັດວຽກຂະນະ session active ແລະ ເນັ້ນປຸ່ມ.

- [x] **T-084** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-030 (ຕັ້ງຄ່າກ້ອງໃນ UI, password write-only), FR-031 (ຄີບອດ PTZ + ເນັ້ນປຸ່ມ), NFR-015, A-14, E-34..E-38, US-017, §6.7; AD-21/AD-22, ກະແຈ `camera_ip/user/password` ໃນ `settings`, API #29–#30, ຮູບຮ່າງ, ໝາຍເຫດ ແລະ ຄວາມສ່ຽງ; ອັບເດດ `architecture.md` §1.3, §2, §3, §4, §5, §6, §7.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງກັນ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-12): `requirements.md` ເພີ່ມ §2.8 (FR-030/FR-031), NFR-015, A-14, E-34..E-38, US-017 ແລະ §6.7; `architecture.md` ເພີ່ມ AD-21 (ການຕັ້ງຄ່າໃນ `settings`, `.env` ເປັນຄ່າເລີ່ມຕົ້ນ, password write-only) ແລະ AD-22 (ຄີບອດ), API #29–#30, `CameraConfig` shape, `CameraConfigService`, ກະແຈ `camera_*` ໃນ §5.2, ໝາຍເຫດ NFR-015 ແລະ ຄວາມສ່ຽງ; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-085** Backend: `camera_ip/user/password` ໃນ `settings` (seed ຈາກ env, password write-only), `GET/PUT /camera/config` (409 ຖ້າ active, 422 ຖ້າ IP/user ຫວ່າງ), manager ອ່ານຄ່າຈາກ DB ແລະ 503 ຖ້າຍັງບໍ່ຕັ້ງຄ່າ; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ ແລະ password ບໍ່ຖືກສົ່ງກັບ/log.
  ສຳເລັດ (2026-12-12): `services/camera_config_service.py` (ອ່ານ/ຂຽນ `camera_ip/user/password` ໃນ `settings`, ຄ່າເລີ່ມຕົ້ນຈາກ env, `public_config()` ບໍ່ມີ password); `init_db` seed ກະແຈທັງສາມ (insert-only; ກວດແລ້ວໃນ dev DB); `GET /camera/config` ແລະ `PUT /camera/config` (409 ຖ້າ session active, 422 ຖ້າ IP/user ຫວ່າງ, password ຫວ່າງ = ຮັກສາເດີມ); manager ອ່ານຄ່າຈາກ DB ຕອນ start/continue ແລະ 503 ຖ້າຍັງບໍ່ຕັ້ງຄ່າ. 5 ການທົດສອບໃໝ່ + ອັບເດດ init_db tests; **200 ການທົດສອບ backend ຜ່ານ**, ruff ສະອາດ. Password ບໍ່ປາກົດໃນ response/CSV/log.
- [x] **T-086** UI: ຟອມຕັ້ງຄ່າກ້ອງ (IP/user/password, ສະຖານະ password_set), ທາງລັດລູກສອນ ← ↑ → ↓ ພ້ອມເນັ້ນປຸ່ມ; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `types/camera.ts` ເພີ່ມ `CameraConfig`/`CameraConfigInput`; `api/camera.ts` ເພີ່ມ `getCameraConfig()`/`saveCameraConfig()`; `CameraView.vue` ມີຟອມ "ການຕັ້ງຄ່າກ້ອງ" (IP, ຊື່ຜູ້ໃຊ້, ລະຫັດຜ່ານ, ສະຖານະ password_set, ບັນທຶກ) ເມື່ອບໍ່ມີ session, ປິດປຸ່ມເລີ່ມຖ້າຍັງບໍ່ມີ IP/user; ລູກສອນ ← ↑ → ↓ ເທິງ `window` ຂະນະ session active (ຂ້າມ input/textarea, ctrl/meta/alt), ປຸ່ມທີ່ກົງກັນເນັ້ນດ້ວຍ `.active` ຮ່ວມກັບ pointer, `keyup`/`blur` ສົ່ງ `Stop`. 4 ການທົດສອບໃໝ່ (config load/save, ຄີ + highlight, ຂ້າມຂະນະພິມ, ປິດ start); **109 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-087** ກວດກັບກ້ອງຈິງ (ຕັ້ງຄ່າ, ຄີບອດ) ແລະ ທົບທວນໄລຍະທີ 14.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t087_camera_config_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t087_camera_config_check.py` ກັບ app/ກ້ອງຈິງ: GET config ສາທາລະນະ (ບໍ່ມີ password), `password_set`, PUT ແບບ write-only, session start ດ້ວຍ config ທີ່ບັນທຶກ (201, 5.7 s), 409 ຂະນະ active, ຢຸດ ແລະ PUT ໄດ້ອີກ — **7/7 PASS**. ພົບວ່າ password ໃນ DB ບໍ່ກົງກັບ `backend/.env` ແລະ ເຮັດໃຫ້ RTSP ຄ້າງ; ຫຼັງ sync ຈາກ `.env` ຜ່ານ. ກວດ keyboard ໃນ Chromium (mock API): ລູກສອນ ArrowRight ເນັ້ນປຸ່ມ ແລະ ສົ່ງ start/stop ຢ່າງລະ 1 ຄັ້ງ — PASS (`eval/results/t087_keyboard_check.json`). ການທົບທວນໄລຍະທີ 14: **PASS**.

**ການທົບທວນໄລຍະທີ 14 (2026-12-12): PASS.** T-084..T-087 ສຳເລັດ: ຕັ້ງຄ່າກ້ອງໃນ UI (DB, password write-only), ການອ່ານ config ຈາກ DB ຕອນ start/continue ແລະ ທາງລັດຄີບອດ PTZ ພ້ອມເນັ້ນປຸ່ມ. ກວດຄືນ: 200 ການທົດສອບ backend + ruff, 109 ການທົດສອບ frontend + lint/build; ກວດກ້ອງຈິງ **7/7** ແລະ keyboard Chromium PASS. ບົດຮຽນ: `init_db` seed ຄ່າຄັ້ງດຽວ; ຖ້າ `.env` ປ່ຽນຫຼັງ seed, DB ຍັງໃຊ້ຄ່າເກົ່າ — ແກ້ຜ່ານໜ້າ "ກ້ອງ" ຫຼື sync ຄືນ. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 14:** ຕັ້ງ IP/user/password ຈາກໜ້າໄດ້ (password write-only), ເລີ່ມ session ດ້ວຍຄ່າທີ່ບັນທຶກ, ແລະ ຄວບຄຸມ PTZ ດ້ວຍລູກສອນພ້ອມເນັ້ນປຸ່ມ.

---

---

## ໄລຍະທີ 15 — ລຶບ session (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ລຶບໄດ້ສະເພາະ session ທີ່ຢຸດແລ້ວ; ບໍ່ມີໄຟລ໌ມີເດຍ.

- [x] **T-088** ລຶບ session: `DELETE /camera/sessions/{id}` (204; 404 ຖ້າບໍ່ມີ; 409 ຖ້າ active), ລຶບແຖວ `session_people` ຕາມ cascade, ບໍ່ມີໄຟລ໌; ປຸ່ມ "ລຶບ" ໃນປະຫວັດ/ລາຍລະອຽດພ້ອມ `ConfirmDialog`; ທົດສອບ backend ແລະ frontend.
  ສຳເລັດເມື່ອ: ການທົດສອບ, lint ແລະ build ຜ່ານ; ບຸກຄົນໃນຄັງຮູບບໍ່ຖືກລຶບ.
  ສຳເລັດ (2026-12-12): `CameraSessionManager.delete()` (active → 409, ບໍ່ມີ → 404, ລຶບແຖວ + cascade, ບໍ່ມີໄຟລ໌), `DELETE /camera/sessions/{id}` (204); UI ປຸ່ມ "ລຶບ" ເທິງ session ທີ່ຢຸດ (ປະຫວັດ + ລາຍລະອຽດ) ພ້ອມ `ConfirmDialog`, ອັບເດດລາຍການຫຼັງລຶບ. 3 ການທົດສອບ API (ລຶບ + ແຖວຜູ້ທີ່ພົບ, active 409, 404) ແລະ 3 ການທົດສອບ view (ຢືນຢັນ, ຍົກເລີກ, active ບໍ່ມີປຸ່ມ); **203 backend + 112 frontend ຜ່ານ**, ruff/lint/build ສະອາດ. ການທົບທວນໄລຍະທີ 15: **PASS**.

**ການທົບທວນໄລຍະທີ 15 (2026-12-12): PASS.** T-088 ສຳເລັດ: ລຶບ session ທີ່ຢຸດແລ້ວພ້ອມແຖວຜູ້ທີ່ພົບ, ບຸກຄົນໃນຄັງຮູບຍັງຄົງຢູ່, ບໍ່ມີໄຟລ໌. ກວດຄືນ: 203 backend + ruff, 112 frontend + lint/build. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 15:** ລຶບ session ທີ່ຢຸດແລ້ວຈາກປະຫວັດໄດ້ ພ້ອມການຢືນຢັນ.

---

---

## ໄລຍະທີ 16 — ຍ້າຍການຕັ້ງຄ່າກ້ອງໄປໜ້າການຕັ້ງຄ່າ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ການຕັ້ງຄ່າກ້ອງເປັນການຕັ້ງຄ່າລະບົບ; ໜ້າກ້ອງສະແດງສະຫຼຸບ + ລິ້ງ.

- [x] **T-089** ຍ້າຍຟອມ IP/user/password ໄປ `SettingsView` ເປັນ component `CameraConfigForm` (anchor `#camera`); ໜ້າກ້ອງເຫຼືອສະຫຼຸບການຕັ້ງຄ່າ + ລິ້ງ "ແກ້ໄຂ", ປິດ start ຖ້າຍັງບໍ່ຕັ້ງຄ່າ; ອັບເດດ tests.
  ສຳເລັດເມື່ອ: ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): ສ້າງ `components/CameraConfigForm.vue` (load/save, `password_set`, ສະແດງ 409 ຖ້າ session active) ແລະ ໃຊ້ໃນ `SettingsView` ພາຍໃຕ້ `<section id="camera">`; `CameraView` ລຶບຟອມ, ສະແດງ "ກ້ອງ: ip · user · ມີ/ບໍ່ມີລະຫັດຜ່ານ" ຫຼື "ຍັງບໍ່ໄດ້ຕັ້ງຄ່າກ້ອງ" ພ້ອມລິ້ງ `/settings#camera`; start ຍັງປິດຈົນຕັ້ງຄ່າ. ຍ້າຍ tests ໄປ `CameraConfigForm.spec.ts` (2), ເພີ່ມ test ໃນ `SettingsView.spec.ts`, ອັບເດດ CameraView mocks; **114 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ. ການທົບທວນໄລຍະທີ 16: **PASS**.

**ການທົບທວນໄລຍະທີ 16 (2026-12-12): PASS.** T-089 ສຳເລັດ: ຟອມການຕັ້ງຄ່າກ້ອງຢູ່ໜ້າການຕັ້ງຄ່າ, ໜ້າກ້ອງສະແດງສະຫຼຸບ + ລິ້ງ. ກວດຄືນ: 114 frontend + lint/build; backend ບໍ່ປ່ຽນ (203). ຍັງບໍ່ໄດ້ commit.

---

---

## ໄລຍະທີ 17 — ຮູບຕັດທີ່ດີທີ່ສຸດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ໜຶ່ງຮູບຕັດຕໍ່ຄົນທີ່ຖືກຮັບຮູ້, ແທນເມື່ອຄະແນນດີຂຶ້ນ; Unknown ບໍ່ເກັບ.

- [x] **T-090** Backend ຮູບຕັດ: ຄໍລັມ `session_people.crop_path` + migration, `StorageService.save_session_crop()` (`sessions/{session_id}/`), worker ເກັບ/ແທນຮູບຄະແນນສູງສຸດ (ລຶບໄຟລ໌ເກົ່າຫຼັງ commit, cleanup ເມື່ອ rollback), API `crop_url`, ລຶບ session ລຶບຮູບ; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ; ຮູບໜຶ່ງຕໍ່ຄົນ, Unknown ບໍ່ມີ, ລຶບ session ລຶບໄຟລ໌.
  ສຳເລັດ (2026-12-12): `session_people.crop_path` (nullable) + idempotent `ALTER TABLE` ໃນ `init_db`; `save_session_crop()` ຂຽນ `sessions/{session_id}/{uuid}.jpg`; `_upsert` ເກັບຮູບຕອນເຫັນຄັ້ງທຳອິດ ແລະ ແທນເມື່ອ similarity ສູງຂຶ້ນ (ໄຟລ໌ເກົ່າຖືກລຶບຫຼັງ commit; ໄຟລ໌ໃໝ່ຖືກລຶບຖ້າ rollback); API ສົ່ງ `crop_url`; ລຶບ session ລຶບຮູບຕັດ, ລຶບບຸກຄົນບໍ່ລຶບ. 1 ການທົດສອບ API ໃໝ່ (crop ດຽວ, media 200, ລຶບ session → 404); **204 backend ຜ່ານ**, ruff ສະອາດ. UI ເປັນ T-091.
- [x] **T-091** UI ຮູບຕັດ: ສະແດງ thumbnail ໃນລາຍຊື່ live ແລະ ລາຍລະອຽດປະຫວັດ; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ຮູບສະແດງກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `CameraPerson.crop_url`; ລາຍຊື່ live ແລະ ລາຍລະອຽດປະຫວັດສະແດງ thumbnail 3.5rem (`img.crop`, `object-fit: cover`); tests ກວດ `src`; **114 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-092** ກວດກັບກ້ອງຈິງ (ຮູບຕັດ) ແລະ ທົບທວນໄລຍະທີ 17.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t092_camera_crop_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t092_camera_crop_check.py` ກັບກ້ອງຈິງ: ຮັບຮູ້ 1 ຄົນ (id 10), ມີ `crop_url` ແລະ media JPEG 200, ໄຟລ໌ຮູບຕັດ 1 ໄຟລ໌ຕໍ່ຄົນ, **ຄະແນນດີຂຶ້ນແລ້ວຮູບຖືກແທນຈິງ**, ລຶບ session → ໄຟລ໌ 0 ແລະ media 404; **7/7 PASS** → `eval/results/t092_camera_crop_check.txt`. ການທົບທວນໄລຍະທີ 17: **PASS**.

**ການທົບທວນໄລຍະທີ 17 (2026-12-12): PASS.** T-090..T-092 ສຳເລັດ: ເກັບຮູບຕັດຄະແນນສູງສຸດຕໍ່ຄົນຕໍ່ session, ແທນເມື່ອດີຂຶ້ນ, ສະແດງ thumbnail, ບໍ່ເກັບ Unknown, ລຶບພ້ອມ session ແລະ ຄົງຢູ່ເມື່ອລຶບບຸກຄົນ. ກວດຄືນ: 204 backend + ruff, 114 frontend + lint/build; ກວດກ້ອງຈິງ 7/7. ຂໍ້ຈຳກັດ: ຮູບໃບໜ້າຖືກເກັບໃນ `storage/sessions/` (git-ignored, localhost); ຜູ້ໃຊ້ຮັບຜິດຊອບການເຜີຍແຜ່. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 17:** ແຕ່ລະຄົນທີ່ຖືກຮັບຮູ້ມີຮູບຕັດຄະແນນສູງສຸດໜຶ່ງຮູບ ແລະ ສະແດງໃນ UI.

---

---

## ໄລຍະທີ 18 — ເປີດຮູບຕັດເຕັມຂະໜາດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້.

- [x] **T-093** ຄລິກ thumbnail ຮູບຕັດໃນລາຍຊື່ live ຫຼື ປະຫວັດ → ເປີດຮູບເຕັມໃນແທັບໃໝ່ (`target="_blank"`, `rel="noopener noreferrer"`); ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ລິ້ງມີ href/target ຖືກຕ້ອງ; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): ຫຸ້ມ `img.crop` ດ້ວຍ `<a class="crop-link" :href="crop_url" target="_blank" rel="noopener noreferrer">` ໃນລາຍຊື່ live ແລະ ລາຍລະອຽດປະຫວັດ, ພ້ອມ `aria-label`; tests ກວດ href/target/rel. **114 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ. ການທົບທວນໄລຍະທີ 18: **PASS**.

**ການທົບທວນໄລຍະທີ 18 (2026-12-12): PASS.** T-093 ສຳເລັດ; ບໍ່ມີການປ່ຽນ backend. ຍັງບໍ່ໄດ້ commit.

---

---

## ໄລຍະທີ 19 — frame ເຕັມຄູ່ກັບຮູບຕັດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ຮູບຕັດຍັງເປັນ thumbnail; frame ເຕັມຖືກເກັບຄູ່ກັນ ແລະ ເປີດເມື່ອຄລິກ.

- [x] **T-094** Backend frame ເຕັມ: `session_people.frame_path` + migration, `save_session_frame()` (`sessions/{id}/f_*.jpg`), ບັນທຶກ/ແທນ frame ພ້ອມຮູບຕັດ, API `frame_url`, ລຶບ session ລຶບທັງສອງ, cleanup ຮູ້ຈັກ frame; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ; ຮູບຕັດ + frame ຕໍ່ຄົນ, ລຶບພ້ອມ session.
  ສຳເລັດ (2026-12-12): `frame_path` (nullable) + idempotent ALTER; `save_session_frame()` ຂຽນ `sessions/{session_id}/f_*.jpg`; `_upsert` ເກັບ/ແທນ **ຮູບຕັດ + frame ພ້ອມກັນ** ເມື່ອຄະແນນດີຂຶ້ນ (cleanup ເມື່ອ rollback); API ສົ່ງ `frame_url`; ລຶບ session ລຶບທັງສອງ; `cleanup_orphans` ຮູ້ຈັກ `frame_path`. ອັບເດດ test (2 ໄຟລ໌, frame 200/404); **204 backend ຜ່ານ**, ruff ສະອາດ. UI ເປັນ T-095.
- [x] **T-095** UI: ລິ້ງ thumbnail ເປີດ `frame_url` (fallback `crop_url`) ໃນແທັບໃໝ່; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ລິ້ງຊີ້ frame; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `CameraPerson.frame_url`; ລິ້ງ thumbnail ໃຊ້ `frame_url ?? crop_url` (thumbnail ຍັງເປັນຮູບຕັດ), aria-label ປ່ຽນເປັນ "ເປີດ frame ເຕັມ"; tests ກວດ href ຊີ້ frame. **114 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-096** ກວດກັບກ້ອງຈິງ (crop + frame) ແລະ ທົບທວນໄລຍະທີ 19.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t096_camera_frame_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t096_camera_frame_check.py` ກັບກ້ອງຈິງ: ຮັບຮູ້ 1 ຄົນ (id 10), crop (191×268) ແລະ frame (896×512) ເປັນ JPEG 200, 2 ໄຟລ໌ຕໍ່ຄົນ, **ຄະແນນດີຂຶ້ນແລ້ວທັງ crop ແລະ frame ຖືກແທນຈິງ**, ລຶບ session → 0 ໄຟລ໌ ແລະ media 404 ທັງສອງ; **8/8 PASS** → `eval/results/t096_camera_frame_check.txt`. ການທົບທວນໄລຍະທີ 19: **PASS**.

**ການທົບທວນໄລຍະທີ 19 (2026-12-12): PASS.** T-094..T-096 ສຳເລັດ: ເກັບ frame ເຕັມຄູ່ກັບຮູບຕັດ, ແທນພ້ອມກັນເມື່ອຄະແນນດີຂຶ້ນ, ລິ້ງ thumbnail ເປີດ frame, ລຶບພ້ອມ session. ກວດຄືນ: 204 backend + ruff, 114 frontend + lint/build; ກວດກ້ອງຈິງ 8/8. ຍັງບໍ່ໄດ້ commit.

**ທາງອອກໄລຍະທີ 19:** ແຕ່ລະຄົນມີຮູບຕັດ thumbnail ແລະ frame ເຕັມທີ່ເປີດໄດ້.

---

---

## ໄລຍະທີ 20 — ແກ້ bug ສະຕຣີມຫຼັງສືບຕໍ່ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ລາຍງານໂດຍຜູ້ໃຊ້ 2026-12-12: ຫຼັງຢຸດ session ແລ້ວສືບຕໍ່, ວິດີໂອບໍ່ສະຕຣີມ.

- [x] **T-097** ແກ້ URL ສະຕຣີມໃຫ້ປ່ຽນທຸກຄັ້ງທີ່ attach session (`&v=<nonce>`) ແລະ ໃສ່ `:key` ໃນ `<img>` ເພື່ອບັງຄັບ request ໃໝ່; ເພີ່ມ regression test.
  ສຳເລັດເມື່ອ: start → stop → continue ແລ້ວ URL ຂອງ stream ປ່ຽນ; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): ສາເຫດແມ່ນ session id ດຽວກັນຫຼັງ continue → `<img src>` ຄືເກົ່າ → browser ອາດໃຊ້ request ທີ່ຢຸດໄປ. ແກ້ໂດຍ `streamNonce` ເພີ່ມທຸກຄັ້ງທີ່ start/continue/resume ແລະ `:key="streamUrl"`. Regression test ຢືນຢັນ URL ປ່ຽນ; **115 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ. ການທົບທວນໄລຍະທີ 20: **PASS**.

**ການທົບທວນໄລຍະທີ 20 (2026-12-12): PASS.** T-097 ສຳເລັດ; ບໍ່ມີການປ່ຽນ backend. ຍັງບໍ່ໄດ້ commit.

---

---

## ໄລຍະທີ 21 — ໝວດທີ່ຈັດການໄດ້ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ໝວດມີ `key` ຄົງທີ່ ແລະ `name` ສະແດງທີ່ແກ້ໄດ້; ລຶບໄດ້ສະເພາະໝວດທີ່ບໍ່ມີຄົນໃຊ້.

- [x] **T-098** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-035 (CRUD ໝວດ + ບລັອກການລຶບຖ້າໃຊ້ຢູ່), FR-036 (ບຸກຄົນໃຊ້ໝວດທີ່ມີຢູ່), A-16, E-42..E-46, US-020, §6.11; AD-25, ຕາຕະລາງ `categories`, ການປ່ຽນ `persons.category` (key), API #32–#35, ຮູບຮ່າງ, ໝາຍເຫດ, ຄວາມສ່ຽງ, Phase 21.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-12): `requirements.md` ເພີ່ມ §2.11 (FR-035/FR-036), A-16, E-42..E-46, US-020 ແລະ §6.11; `architecture.md` ເພີ່ມ AD-25, ຕາຕະລາງ `categories` (`key`/`name`), API #32–#35, ຮູບຮ່າງ `Category`, `CategoryService`/`CategoryManager`, ໝາຍເຫດ ແລະ ຄວາມສ່ຽງ migration; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-099** Backend: model `Category`, seed 3 ໝວດ, migration rebuild `persons` (ເອົາ CHECK), service ກວດ key, API `GET/POST/PATCH/DELETE /categories` (409 `DUPLICATE_CATEGORY`/`CATEGORY_IN_USE`, 422 ຖ້າ key ບໍ່ມີ); ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບ ແລະ migration ຜ່ານ; ຂໍ້ມູນເດີມຄົງຢູ່.
  ສຳເລັດ (2026-12-12): `models/category.py` (`key`/`name` NOCASE unique), `category_service` (seed 3 ໝວດ, list + person_count, ສ້າງ key `cat_*`, rename, ລຶບແບບບລັອກຖ້າໃຊ້ຢູ່, `ensure_category`), `errors` (`DUPLICATE_CATEGORY`, `CATEGORY_IN_USE`), API `/categories` #32–#35, ບຸກຄົນ/analysis ກວດ key; `init_db` rebuild `persons` ໂດຍບໍ່ມີ CHECK (FK off/on + `foreign_key_check`) ແລະ seed ໝວດ; conftest seed ໝວດ. ກວດ dev DB: 6 ບຸກຄົນຄົງຢູ່, ບໍ່ມີ CHECK, 3 ໝວດ, FK ສະອາດ. 7 ການທົດສອບໃໝ່ + migration test; **213 backend ຜ່ານ**, ruff ສະອາດ. UI ເປັນ T-100.
- [x] **T-100** UI: `CategoryManager` ໃນໜ້າການຕັ້ງຄ່າ; ຟອມບຸກຄົນ/AssignDialog/ຕົວກອງໂຫຼດໝວດຈາກ API; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `types/category.ts` + `api/categories.ts` + `stores/categories.ts` (cache + `nameOf`); `CategoryManager.vue` (ລາຍການ + ຈຳນວນຄົນ, ເພີ່ມ, ປ່ຽນຊື່ໃນແຖວ, ລຶບພ້ອມ `ConfirmDialog` ແລະ ຂໍ້ຄວາມ 409) ໃນ `SettingsView`; `PersonForm`, `AssignFaceDialog`, `PersonsView` ແລະ `PersonDetailView` ໂຫຼດໝວດຈາກ API ແລະ ສະແດງຊື່ສະແດງ (ບໍ່ມີ label ຄົງທີ່); ຂໍ້ຄວາມ `DUPLICATE_CATEGORY`/`CATEGORY_IN_USE`. 3 ການທົດສອບໃໝ່ + ອັບເດດ mocks; **118 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-101** ກວດກັບຂໍ້ມູນຈິງ/ກ້ອງຈິງ (ໝວດ) ແລະ ທົບທວນໄລຍະທີ 21.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t101_category_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t101_category_check.py` ກັບຂໍ້ມູນ dev ຈິງ: 3 ໝວດ seed ຢູ່, ສ້າງໝວດ (`cat_7c84ba2a`), ບຸກຄົນໃຊ້ key ໃໝ່, rename ປ່ຽນພຽງຊື່ສະແດງ, ລຶບຂະນະໃຊ້ຢູ່ໄດ້ 409 `CATEGORY_IN_USE` (person_count 1), ລຶບບຸກຄົນ ແລ້ວລຶບໝວດໄດ້, ຂໍ້ມູນຊົ່ວຄາວຖືກລຶບ (ບຸກຄົນ 6 → 6); **7/7 PASS** → `eval/results/t101_category_check.txt`. ການທົບທວນໄລຍະທີ 21: **PASS**.

**ການທົບທວນໄລຍະທີ 21 (2026-12-12): PASS.** T-098..T-101 ສຳເລັດ: ໝວດຢູ່ໃນຕາຕະລາງ `categories` (`key` ຄົງທີ່, `name` ແກ້ໄດ້), CRUD ຜ່ານ API, ບຸກຄົນໃຊ້ key ທີ່ມີຢູ່, ລຶບຖືກບລັອກຂະນະມີຄົນໃຊ້, ແລະ UI ໂຫຼດໝວດຈາກ API ໃນທຸກຟອມ/ຕົວກອງ. ກວດຄືນ: 213 ການທົດສອບ backend + ruff, 118 ການທົດສອບ frontend + lint/build; ກວດຂໍ້ມູນຈິງ **7/7 PASS**. ຂໍ້ຈຳກັດ: ການລຶບໝວດທີ່ມີຄົນໃຊ້ຖືກປະຕິເສດ (ຕ້ອງຍ້າຍຄົນອອກກ່ອນ); ບໍ່ມີການລຶບແບບ cascade. ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 22 — ຂອບເຂດໝວດສຳລັບການຈັບຄູ່ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-12 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ຜູ້ໃຊ້ເລືອກ "ໝວດທັງໝົດ" ຫຼື ໝວດໜຶ່ງ ກ່ອນການວິເຄາະ ຫຼື ເລີ່ມ session; ມີຄ່າ = ຈັບຄູ່ສະເພາະຄົນໃນໝວດນັ້ນ.

- [x] **T-102** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-037/FR-038, A-17, E-47..E-49, US-021, §6.12; AD-26, `category?` ໃນ API #2/#16/#20, `category_used` ໃນ `analyses`/`video_analyses`/`camera_sessions`, ຮູບຮ່າງ, `CategoryScopeSelect`, ຄວາມສ່ຽງ migration ແລະ Phase 22.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-12): `requirements.md` ເພີ່ມ §2.12, A-17, E-47..E-49, US-021 ແລະ §6.12; `architecture.md` ເພີ່ມ AD-26, `category?` ໃນ `POST /analyses`/`POST /video-analyses`/`POST /camera/sessions`, `category_used` ໃນສາມຕາຕະລາງ (NULL = ທັງໝົດ), ຮູບຮ່າງ, ໝາຍເຫດ, `CategoryScopeSelect` ແລະ ຄວາມສ່ຽງ migration; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-103** Backend: `GalleryIndex` ເກັບ key ໝວດ ແລະ ກັ່ນຕອງໃນ `match()`; ຮັບ `category?` ໃນສາມ endpoint (ກວດ key → 422 `VALIDATION_ERROR`), ບັນທຶກ `category_used`, ເພີ່ມຖັນແບບ idempotent, ສົ່ງ `category_used` ໃນຜົນ/ປະຫວັດ; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ; scope ຈຳກັດການຈັບຄູ່ ແລະ ຖືກບັນທຶກ; ຂໍ້ມູນເດີມບໍ່ປ່ຽນ.
  ສຳເລັດ (2026-12-12): `GalleryIndex` ເກັບ key ໝວດຕໍ່ຮູບອ້າງອິງ (`build_from_session` join `persons`) ແລະ `match(..., category)` ກັ່ນຕອງ; `analyze`/`analyze_video`/`CameraSessionManager.start` ຮັບ `category?` (ວ່າງ = ທັງໝົດ, key ບໍ່ມີ → 422), ບັນທຶກ `category_used`; manager ໃຊ້ scope ເດີມຕອນ continue. ເພີ່ມຖັນ `category_used` ໃນ 3 ຕາຕະລາງດ້ວຍ idempotent ALTER (dev DB ກວດແລ້ວ). ຜົນ/ປະຫວັດສົ່ງ `category_used`. 11 ການທົດສອບໃໝ່; **224 backend ຜ່ານ**, ruff ສະອາດ.
- [x] **T-104** UI: `CategoryScopeSelect` ໃນ Analyze/Video/Camera (ຄ່າເລີ່ມຕົ້ນ "ໝວດທັງໝົດ"), ສົ່ງ `category` ກັບ request, ປິດການປ່ຽນຂະນະ session active, ສະແດງ scope ໃນຜົນ/ປະຫວັດ; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ສາມໜ້າເລືອກ scope ໄດ້ ແລະ ການທົດສອບ, lint, build ຜ່ານ.
  ສຳເລັດ (2026-12-12): `CategoryScopeSelect.vue` (ໂຫຼດໝວດຈາກ store, "ໝວດທັງໝົດ" = `null`); `ImageUploader`/`VideoUploader` ສົ່ງ `category`; Analyze, Video ແລະ Camera ມີໂຕເລືອກ (Camera ປິດຂະນະເລີ່ມ ແລະ ຟອມຖືກເຊື່ອງຂະນະ session active); ຜົນ, ປະຫວັດ ແລະ ລາຍລະອຽດ session ສະແດງຂອບເຂດ. 7 ການທົດສອບໃໝ່ (component + ສາມໜ້າ); **125 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-105** ກວດກັບຂໍ້ມູນຈິງ (ສອງໝວດ) ແລະ ທົບທວນໄລຍະທີ 22.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t105_category_scope_check.txt` ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-12): `backend/scripts/t105_category_scope_check.py` ກັບ engine ຈິງ `buffalo_s` ແລະ ມີເດຍ demo ທ້ອງຖິ່ນ: ສ້າງສອງໝວດ/ສອງຄົນຊົ່ວຄາວ, ຮູບກຸ່ມດຽວກັນ — scope A ໄດ້ສະເພາະຄົນ A, scope B ໄດ້ສະເພາະຄົນ B, "ທັງໝົດ" ໄດ້ທັງສອງ; ວິດີໂອ 2 s ຈາກຮູບດຽວກັນກໍຄືກັນ; `category_used` ຖືກບັນທຶກ; ຂໍ້ມູນຊົ່ວຄາວຖືກລຶບ (ບຸກຄົນ 6→6, ໝວດ 5→5); **8/8 PASS** → `eval/results/t105_category_scope_check.txt`. README ອັບເດດ. ການທົບທວນໄລຍະທີ 22: **PASS**.

**ການທົບທວນໄລຍະທີ 22 (2026-12-12): PASS.** T-102..T-105 ສຳເລັດ: ເລືອກ "ໝວດທັງໝົດ" ຫຼື ໝວດໜຶ່ງ ໃນ Analyze, Video ແລະ Camera; scope ຈຳກັດການຈັບຄູ່ (ຄົນນອກໝວດເປັນ Unknown), ຖືກບັນທຶກເປັນ `category_used` ແລະ ສະແດງໃນຜົນ/ປະຫວັດ; session ທີ່ສືບຕໍ່ໃຊ້ scope ເດີມ. ກວດຄືນ: 224 ການທົດສອບ backend + ruff, 125 ການທົດສອບ frontend + lint/build; ກວດຂໍ້ມູນຈິງ **8/8 PASS**. ຂໍ້ຈຳກັດ: ເລືອກໄດ້ໝວດດຽວ (ບໍ່ແມ່ນຫຼາຍໝວດ), ປ່ຽນ scope ບໍ່ໄດ້ຂະນະ session active; ການຈັບຄູ່ຂອງກ້ອງໃຊ້ matcher ດຽວກັນ ແລະ ກວດດ້ວຍ API test (fake stream) ແທນການລັນກ້ອງຈິງ. ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 23 — ກ້ອງຄອມພິວເຕີ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ໃຊ້ໜ້າ "ກ້ອງ" ດຽວກັນກັບໂຕເລືອກແຫຼ່ງ (Reolink / ຄອມພິວເຕີ); webcam ຖືກເປີດດ້ວຍ OpenCV ຝັ່ງ backend ແລະ ບໍ່ມີ PTZ. ກວດແລ້ວເຄື່ອງມີ "Integrated Webcam" (2026-12-14, ຍັງບໍ່ໄດ້ເປີດ).

- [x] **T-106** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-039/FR-040, NFR-016, A-18, E-50..E-54, US-022, §2.13, §6.13; AD-27, §1.2.3, `source` ໃນ API #20 ແລະ `camera_sessions`, ຮູບຮ່າງ, ຄວາມສ່ຽງ ແລະ Phase 23.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-14): `requirements.md` ເພີ່ມ §2.13 (FR-039/FR-040), NFR-016, A-18, E-50..E-54, US-022 ແລະ §6.13; `architecture.md` ເພີ່ມ AD-27, §1.2.3, `source?` ໃນ `POST /camera/sessions`, `source` ໃນ `CameraSession`/`CameraSessionSummary`/`camera_sessions`, PTZ 400 ສຳລັບ webcam, ໝາຍເຫດ, ຄວາມສ່ຽງ ແລະ Phase 23; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-107** Backend: ຮັບ `source?` ໃນ `POST /camera/sessions` (ຄ່າອື່ນ → 422), ເພີ່ມຖັນ `source` ແບບ idempotent (DEFAULT `reolink`), ເປີດ webcam ດ້ວຍ OpenCV (`VISAGE_WEBCAM_INDEX`, ລອງ `CAP_DSHOW` ກ່ອນເທິງ Windows), ໃຊ້ worker/MJPEG/ການຮັບຮູ້/ຮູບຕັດ+frame ດຽວກັນ, ບໍ່ອ່ານການຕັ້ງຄ່າ Reolink ສຳລັບ webcam, ສືບຕໍ່ໃຊ້ແຫຼ່ງເດີມ, PTZ → 400 ສຳລັບ webcam, `source` ໃນຜົນ/ປະຫວັດ; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບ (fake capture) ຜ່ານ; migration ບໍ່ເຮັດໃຫ້ຂໍ້ມູນເດີມປ່ຽນ.
  ສຳເລັດ (2026-12-14): `config.webcam_index` + `VISAGE_WEBCAM_INDEX` (`.env.example`); `models/camera.py` ເພີ່ມ `source` + CHECK; `init_db` ເພີ່ມຖັນ `source` idempotent (DEFAULT `'reolink'`; dev DB ມີແລ້ວ ແຖວເດີມ 2 ແຖວ = `reolink`); `schemas/camera.py` ເພີ່ມ `source` (`Literal["reolink","webcam"]`); `camera_service` ຮັບ source `int` ແລະ `_open_webcam_capture` (Windows: `CAP_DSHOW` → `CAP_ANY` → default); `CameraSessionManager` ເລີ່ມ/ສືບຕໍ່ຕາມ `source` ໂດຍບໍ່ອ່ານ config Reolink ສຳລັບ webcam, PTZ → 400, `source` ໃນຜົນ/ປະຫວັດ. ທົດສອບໃໝ່: config, unit capture/fallback, migration, API webcam/no-config/no-PTZ/continue, invalid source, no frames → 503. **230 backend ຜ່ານ**, ruff ສະອາດ.
- [x] **T-108** UI: ໂຕເລືອກແຫຼ່ງ (Reolink / ກ້ອງຄອມພິວເຕີ) ໃນ `CameraView`; ສະແດງສະຫຼຸບການຕັ້ງຄ່າ ແລະ ປຸ່ມ/ຄີບອດ PTZ ສະເພາະ Reolink; ບໍ່ບັງຄັບຕັ້ງຄ່າເມື່ອເລືອກ webcam; ສະແດງ `source` ໃນປະຫວັດ/ລາຍລະອຽດ; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-14): `types/camera.ts` ເພີ່ມ `CameraSource` ແລະ `source`; `api/camera.ts` ສົ່ງ `source` (ຄ່າເລີ້ມຕົ້ນ `reolink`); `CameraView.vue` ເພີ່ມ select ແຫຼ່ງກ້ອງ, ສະແດງສະຫຼຸບ/config error ສະເພາະ Reolink, ເລີ່ມໄດ້ໂດຍບໍ່ຕ້ອງຕັ້ງຄ່າເມື່ອເລືອກ webcam, ເຊື່ອງປຸ່ມ/ຄຳແນະນຳ PTZ ແລະ ປິດຄີລູກສອນໃນ session webcam, ສະແດງແຫຼ່ງໃນຄວບຄຸມ session, ປະຫວັດ ແລະ ລາຍລະອຽດ. 2 ການທົດສອບໃໝ່ + ອັບເດດ expectations; **127 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-109** ກວດກັບ webcam ຈິງ (ແລະ engine ຈິງ) ແລະ ທົບທວນໄລຍະທີ 23.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t109_webcam_check.txt` (ເລີ່ມ/ຢຸດ/ປ່ອຍອຸປະກອນ, MJPEG, ການຮັບຮູ້, ບໍ່ມີ PTZ) ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-14): `backend/scripts/t109_webcam_check.py` ກັບ webcam "Integrated Webcam" ຈິງ ແລະ engine `buffalo_s`: ຈັບ frame 640×480 ມີ 1 ໃບໜ້າ, ລົງທະບຽນຄົນຊົ່ວຄາວ + ໝວດຊົ່ວຄາວ, session `webcam` ຮັບຮູ້ໄດ້ (0.8756), MJPEG, crop + frame 200, PTZ 400, ປະຫວັດມີ `source=webcam`, ຢຸດ 0.39 s ແລະ ເປີດ webcam ຄືນໄດ້, ສືບຕໍ່ໄດ້, ລຶບ session ລຶບໄຟລ໌ (404) ແລະ ລຶບຂໍ້ມູນຊົ່ວຄາວຄົບ — **12/12 PASS** → `eval/results/t109_webcam_check.txt`. README ອັບເດດ (ແຫຼ່ງກ້ອງ, `VISAGE_WEBCAM_INDEX`, ຈຳນວນ test 230/127, ຫຼັກຖານ t109).

**ການທົບທວນໄລຍະທີ 23 (2026-12-14): PASS.** T-106..T-109 ສຳເລັດ: ໜ້າ "ກ້ອງ" ດຽວກັນມີໂຕເລືອກແຫຼ່ງ Reolink / ກ້ອງຄອມພິວເຕີ; webcam ເປີດດ້ວຍ OpenCV ຝັ່ງ backend ໂດຍບໍ່ຕ້ອງການຕັ້ງຄ່າ Reolink ແລະ ບໍ່ມີ PTZ; `source` ຖືກບັນທຶກໃນ session, ສະແດງໃນໜ້າ/ປະຫວັດ ແລະ ການສືບຕໍ່ໃຊ້ແຫຼ່ງເດີມ. ກວດຄືນ: 230 ການທົດສອບ backend + ruff, 127 ການທົດສອບ frontend + lint/build; ກວດ webcam ຈິງ **12/12 PASS**. ຂໍ້ຈຳກັດ: webcam ດຽວຕາມ `VISAGE_WEBCAM_INDEX` (ບໍ່ມີໂຕເລືອກຫຼາຍກ້ອງໃນ UI), ບໍ່ມີການບັນທຶກສຽງ; ການກວດຮັບຮູ້ໃຊ້ຄົນຊົ່ວຄາວທີ່ລົງທະບຽນຈາກ frame webcam ດຽວກັນ. ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 24 — ກອບອ້ອມໃນວິດີໂອ ແລະ ກ້ອງສົດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້. ວິດີໂອ: ບັນທຶກກອບຕໍ່ frame ທີ່ສຸ່ມ (1 fps) ແລະ ສະແດງດ້ວຍ overlay ເທິງຕົວຫຼິ້ນ (ຜູ້ໃຊ້ເລືອກ). ກ້ອງ: ແຕ້ມກອບ/ປ້າຍໃສ່ frame MJPEG ຝັ່ງ backend (ຜູ້ໃຊ້ເລືອກ).

- [x] **T-110** ເພີ່ມຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-041/FR-042, NFR-017, A-19, E-55..E-62, US-023/US-024, §2.14, §6.14; AD-28/AD-29 (ແລະ ປັບ AD-14), §1.2.4, `video_frames`/`video_boxes`, `video_analyses.width/height`, ຮູບຮ່າງ `VideoFrame`/`VideoBox`, API #16/#18/#24, ຄວາມສ່ຽງ ແລະ Phase 24.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-14): `requirements.md` ເພີ່ມ §2.14, NFR-017, A-19, E-55..E-62, US-023/US-024 ແລະ §6.14; `architecture.md` ເພີ່ມ AD-28/AD-29, §1.2.4, ປັບ AD-14, ຕາຕະລາງ `video_frames`/`video_boxes`, `width/height`, ຮູບຮ່າງ `VideoFrame`/`VideoBox`, ອັບເດດ component/API/ຄວາມສ່ຽງ ແລະ Phase 24; ບໍ່ມີການປ່ຽນໂຄດ.
- [x] **T-111** Backend (ວິດີໂອ): model `VideoFrame`/`VideoBox`, ເພີ່ມ `video_analyses.width/height` ແບບ idempotent, ເກັບກອບທຸກ frame ທີ່ສຸ່ມ (ປັບເປັນພິກເຊວວິດີໂອຕົ້ນສະບັບ, ຕັດ `max_faces`) ໃນທຸລະກຳດຽວ, ສົ່ງ `width`/`height`/`frames[]` ໃນ response, cascade ລຶບພ້ອມການວິເຄາະ, ລຶບບຸກຄົນ → SET NULL; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ; ຂໍ້ມູນເກົ່າສະແດງ `frames: []`; ບໍ່ມີໄຟລ໌ໃໝ່.
  ສຳເລັດ (2026-12-14): `models/video.py` ເພີ່ມ `VideoFrame` (`video_frames`, UNIQUE `video_analysis_id+time_ms`) ແລະ `VideoBox` (`video_boxes`, FK CASCADE/SET NULL), `VideoAnalysis.width/height`; `models/__init__.py` export; `init_db` ເພີ່ມ `width`/`height` ແບບ idempotent (dev DB ມີແລ້ວ, 5 ການວິເຄາະເກົ່າ width/height = NULL); `video_analysis_service` ເກັບ frame ທຸກອັນ (ລວມອັນທີ່ບໍ່ມີກອບ) ແລະ ກອບປັບເປັນພິກເຊວວິດີໂອຕົ້ນສະບັບ (`_original_box`), ໃນທຸລະກຳດຽວ, ບໍ່ມີໄຟລ໌ໃໝ່; `schemas/video.py` + `api/v1/videos.py` ສົ່ງ `width`/`height`/`frames[] {time_ms, boxes[] {x,y,w,h,person_id,similarity}}`. ທົດສອບໃໝ່: ກອບ/ຄະແນນ/ພິກເຊວ, ບໍ່ມີໜ້າ → boxes ຫວ່າງ, ປັບຂະໜາດ 2000×500 → (750,0,500,500), ລຶບບຸກຄົນ → person_id NULL, ລຶບວິດີໂອ → cascade frames/boxes, ແຖວເກົ່າ → `frames: []`, migration columns. **232 backend ຜ່ານ**, ruff ສະອາດ.
- [x] **T-112** Backend (ກ້ອງ): `CameraStream.set_overlays()` + ແຕ້ມກອບ/ປ້າຍ (ຊື່ + ຄະແນນ / `ບໍ່ຮູ້ຈັກ`) ໃສ່ສຳເນົາ frame ກ່ອນ encode JPEG MJPEG, ຟອນ Noto Serif Lao ມີ fallback OpenCV, worker ສົ່ງ overlay ທຸກຮອບ (ທັງຮູ້ຈັກ ແລະ Unknown), ລ້າງເມື່ອຂາດສະຕຣີມ/ຂະໜາດບໍ່ກົງ; ບໍ່ປ່ຽນ frame RGB ສຳລັບການຮັບຮູ້; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ; Unknown ຍັງບໍ່ຖືກບັນທຶກ; MJPEG ຍັງ ≥ 8 fps ໃນການກວດຈິງ.
  ສຳເລັດ (2026-12-14): `camera_service.py` ເພີ່ມ `OverlayBox`, `draw_overlays()` (Pillow ແຕ້ມກອບ/ປ້າຍສີຂຽວ-ແດງ; ຄົ້ນຫາ TTF ລາວໃນ `frontend/public/fonts/` ແລະ ລະບົບ Windows: Phetsarath OT/Noto Serif Lao/LaoUI; fallback OpenCV `putText`), `CameraStream.set_overlays()/clear_overlays()`, ແຕ້ມໃສ່ສຳເນົາ JPEG ເທົ່ານັ້ນ (frame RGB ບໍ່ປ່ຽນ, ຂະໜາດ frame ບໍ່ກົງ = ບໍ່ແຕ້ມ), ລ້າງເມື່ອຂາດສະຕຣີມ/ຢຸດ. `camera_session_service.py` ສ້າງ overlay ທຸກໃບໜ້າ (ຊື່ · XX% ຫຼື `ບໍ່ຮູ້ຈັກ`) ແລະ ສົ່ງໃຫ້ stream; Unknown ບໍ່ຖືກບັນທຶກ. ທົດສອບໃໝ່: ການແຕ້ມກອບ/ສີ/ບໍ່ປ່ຽນ frame ເດີມ, fallback ບໍ່ມີຟອນ, JPEG ມີ overlay ແຕ່ RGB ບໍ່, ຂະໜາດບໍ່ກົງ, API ປ້າຍຄົນຮູ້ຈັກ/Unknown. **236 backend ຜ່ານ**, ruff ສະອາດ. ອັບເດດ A-19/AD-29 ໃຫ້ກົງກັບການຄົ້ນຫາຟອນ TTF.
- [x] **T-113** UI (ວິດີໂອ): SVG overlay ເທິງ `<video>` ດ້ວຍ `viewBox` ຂອງວິດີໂອ, ຊອກ frame ທີ່ສຸ່ມຫຼ້າສຸດຕາມ `currentTime`, ອັບເດດເມື່ອ `timeupdate`/`seeked`, ປ້າຍຊື່/ຄະແນນ/Unknown, ບໍ່ສະແດງກອບສຳລັບການວິເຄາະເກົ່າທີ່ບໍ່ມີ `frames`; ປະເພດ/API ອັບເດດ; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: overlay ກົງກັບເວລາຫຼິ້ນ ແລະ ການທົດສອບ, lint, build ຜ່ານ.
  ສຳເລັດ (2026-12-14): `types/video.ts` ເພີ່ມ `VideoBox`, `VideoFrame` ແລະ `width`/`height`/`frames` ໃນ `VideoAnalysis`; `VideoView.vue` ຫໍ່ `<video>` ໃນ `.player-wrap`, ເພີ່ມ `<svg class="video-overlay">` ດ້ວຍ `viewBox="0 0 width height"` ແລະ `preserveAspectRatio="xMidYMid meet"`, ເລືອກ frame ທີ່ `time_ms ≤ currentTime*1000` ສຸດທ້າຍ, ອັບເດດເມື່ອ `timeupdate`/`seeked`/`loadedmetadata`/`play`, ກອບສີຂຽວ (ຄົນຮູ້ຈັກ) / ແດງ dashed (Unknown) ພ້ອມປ້າຍ `ຊື່ · XX%` ຫຼື `ບໍ່ຮູ້ຈັກ`, ບໍ່ມີ overlay ເມື່ອ `frames` ຫວ່າງ; `VideoUploader.spec.ts` fixture ອັບເດດ. 2 ການທົດສອບໃໝ່ (sync 0 → 1.2 s, ການວິເຄາະເກົ່າບໍ່ມີ overlay); **129 ການທົດສອບ frontend ຜ່ານ**, lint ແລະ build ສະອາດ.
- [x] **T-114** ກວດກັບຂໍ້ມູນຈິງ (ວິດີໂອ + ກ້ອງ) ແລະ ທົບທວນໄລຍະທີ 24.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t114_boxes_check.txt` (ກອບວິດີໂອກັບ engine ຈິງ, ກອບກ້ອງກັບ webcam/Reolink ຈິງ, fps ≥ 8, MJPEG ມີກອບ, ລຶບຂໍ້ມູນຊົ່ວຄາວຄົບ) ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-14): `backend/scripts/t114_boxes_check.py` ກັບ engine `buffalo_s`, ວິດີໂອ demo (`demo_mbappe_6s.webm`, 1600×900) ແລະ webcam ຈິງ: 7 frame / 16 ກອບ / 5 ກອບຈັບຄູ່ (max 0.9976), ກອບຢູ່ໃນຂອບເຂດພິກເຊວວິດີໂອ, ລຶບບຸກຄົນ → person_id NULL, ລຶບວິດີໂອ → cascade frame/box ແລະ ໄຟລ໌ 404; webcam ຈັບຄູ່ 0.8757, MJPEG ມີກອບຂຽວໃນ JPEG (1781 pixels), 9.0 fps ລວມ overlay, ຢຸດ 0.34 s ແລະ ເປີດ webcam ຄືນໄດ້, ລຶບຂໍ້ມູນຊົ່ວຄາວຄົບ — **19/19 PASS** → `eval/results/t114_boxes_check.txt`. ກວດ dev DB: ບໍ່ມີ frame/box/session/ບຸກຄົນ/ໝວດຊົ່ວຄາວຄ້າງ. README ອັບເດດ (ກອບໃນວິດີໂອ/ກ້ອງ, ຟອນປ້າຍ, ຫຼັກຖານ t114).

**ການທົບທວນໄລຍະທີ 24 (2026-12-14): PASS.** T-110..T-113 ສຳເລັດ: ວິດີໂອບັນທຶກກອບຕໍ່ frame ທີ່ສຸ່ມ (`video_frames`/`video_boxes`, ພິກເຊວວິດີໂອຕົ້ນສະບັບ) ແລະ ສະແດງ SVG overlay ເທິງຕົວຫຼິ້ນຕາມເວລາຫຼິ້ນ; ກ້ອງແຕ້ມກອບ/ປ້າຍ (ລາວ) ໃສ່ JPEG MJPEG ໂດຍບໍ່ປ່ຽນ frame ສຳລັບການຮັບຮູ້. ກວດຄືນ: 236 ການທົດສອບ backend + ruff, 129 ການທົດສອບ frontend + lint/build; ກວດຈິງ **19/19 PASS**. ຂໍ້ຈຳກັດ: ກອບວິດີໂອມີພຽງ frame ທີ່ສຸ່ມ 1 fps (ບໍ່ແມ່ນທຸກ frame, ບໍ່ມີ tracking), ການວິເຄາະເກົ່າບໍ່ມີກອບ, ປ້າຍກ້ອງຕ້ອງມີຟອນ TrueType ລາວ (fallback OpenCV ບໍ່ສະແດງພາສາລາວ); ການກວດກ້ອງໃຊ້ webcam ຈິງ (Reolink ໃຊ້ໂຄດສະຕຣີມ/overlay ດຽວກັນ, ກວດດ້ວຍ API test). ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 25 — ບັນທຶກຄັ້ງທຳອິດຕໍ່ບຸກຄົນໃນ session ກ້ອງ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້: ແຕ່ລະຄົນຖືກຮັບຮູ້/ບັນທຶກພຽງຄັ້ງທຳອິດທີ່ເຫັນ; frame ຕໍ່ໄປຍັງສະແດງກອບ/ປ້າຍດ້ວຍຄ່າ cache ແຕ່ບໍ່ອັບເດດ.

- [x] **T-115** ປ່ຽນພຶດຕິກຳ session ກ້ອງໃຫ້ບັນທຶກຄັ້ງທຳອິດຕໍ່ບຸກຄົນ (backend + ເອກະສານ + ທົດສອບ).
  ສຳເລັດເມື່ອ: ແຖວ `session_people` ບໍ່ຖືກອັບເດດຫຼັງສ້າງ; ກອບ/ປ້າຍຍັງສະແດງດ້ວຍຄ່າ cache; ການທົດສອບ ແລະ ruff ຜ່ານ; ເອກະສານອັບເດດ.
  ສຳເລັດ (2026-12-14): `camera_session_service.py`: cache `_seen_people` (person_id → ຊື່, ຄະແນນ) ໂຫຼດຈາກ `session.people` ຕອນ attach (continue ດ້ວຍ); ຮອບທຳອິດສ້າງແຖວດ້ວຍ `_record_first_sighting` (first_seen = last_seen, sightings = 1, ຄະແນນ/ຮູບຕັດ/frame ຄັ້ງທຳອິດ), ຮອບຕໍ່ໄປຂອງຄົນເຄີຍເຫັນແຕ້ມ overlay ດ້ວຍຄ່າ cache ແລະ ບໍ່ຂຽນ DB/ໄຟລ໌; ລຶບ `_upsert`/stale files; ລ້າງ cache ຕອນຢຸດ/shutdown; ອັບເດດ test start/continue (sightings ຄົງ 1, last_seen/crop/frame ຄົງເດີມ, overlay cache). `requirements.md` §2.15 FR-043, US-025, E-63/E-64, §6.15; `architecture.md` AD-30 (AD-18/AD-23 ໝາຍເຫດ), §1.2.2/1.2.3, component/notes, Phase 25; README. **236 backend ຜ່ານ**, ruff ສະອາດ; frontend ບໍ່ປ່ຽນ (129 ຜ່ານກ່ອນໜ້າ).

**ການທົບທວນໄລຍະທີ 25 (2026-12-14): PASS.** T-115 ສຳເລັດ: ແຕ່ລະບຸກຄົນໃນ session ກ້ອງຖືກບັນທຶກຄັ້ງທຳອິດດຽວ ແລະ ບໍ່ອັບເດດ; ກອບ/ປ້າຍຂອງຄົນເຄີຍເຫັນຍັງສະແດງດ້ວຍຊື່/ຄະແນນ cache; ຄົນໃໝ່ຍັງບັນທຶກຄັ້ງທຳອິດ; Unknown ບໍ່ຖືກບັນທຶກ. ກວດຄືນ: 236 ການທົດສອບ backend + ruff; ການທົດສອບ API ກວມການບໍ່ອັບເດດ (sightings/last_seen/crop/frame/overlay) ແລະ continue. ຂໍ້ຈຳກັດ: `sightings` ຂອງແຖວໃໝ່ເປັນ 1 ສະເໝີ; ບໍ່ໄດ້ລັນກວດກ້ອງຈິງຄືນ (ໃຊ້ API test ດ້ວຍ fake stream/engine ດຽວກັນ). ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 26 — ຄວາມລຽນຂອງກອບ ແລະ ການຫຼິ້ນອັດຕະໂນມັດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້: ຫຼິ້ນວິດີໂອໃໝ່ແບບສຽງປິດອັດຕະໂນມັດ, ສຸ່ມວິດີໂອ 3 fps, ກ້ອງຮັບຮູ້ທຸກໆ 0.4 s, overlay ອັບເດດດ້ວຍ rAF.

- [x] **T-116** ປັບຄ່າເລີ້ມຕົ້ນ ແລະ UI ໃຫ້ກອບລຽນຂຶ້ນ (backend + frontend + ເອກະສານ + ທົດສອບ).
  ສຳເລັດເມື່ອ: ຄ່າເລີ້ມຕົ້ນໃໝ່ຖືກໃຊ້; ວິດີໂອໃໝ່ຫຼິ້ນ muted ອັດຕະໂນມັດ; overlay ອັບເດດ rAF ຂະນະຫຼິ້ນ; ການທົດສອບ/lint/build/ruff ຜ່ານ.
  ສຳເລັດ (2026-12-14): `config.py` + `.env.example` ປ່ຽນ `video_sample_fps` 1→**3** ແລະ `camera_detect_interval_seconds` 1.0→**0.4**; `video_service.py` docstring; tests config defaults + `test_default_sampling_uses_three_fps` (6 frames 0/400/700/1000/1400/1700 ms) + `one_fps` autouse fixture ສຳລັບ test ເດີມ. `VideoView.vue`: `:muted`/`:autoplay` ສຳລັບຜົນໃໝ່ (ເອີ້ນ `play()` ຢ່າງປອດໄພ; ເປີດວິດີໂອເກົ່າບໍ່ autoplay), loop `requestAnimationFrame` ຕອນ play/pause/ended/unmount, ອັບເດດ `currentMs` ທຸກ frame; 2 ການທົດສອບໃໝ່ (muted autoplay + play ຖືກເອີ້ນ; rAF ເລີ່ມ/ຢຸດ). ເອກະສານ: FR-020/023/041/042/044, NFR-013, A-11, E-65, US-026, §2.16/§6.16, AD-14/AD-31, README (3 fps, 0.4 s, autoplay). **237 backend ຜ່ານ**, ruff ສະອາດ; **131 frontend ຜ່ານ**, lint/build ສະອາດ.

**ການທົບທວນໄລຍະທີ 26 (2026-12-14): PASS.** T-116 ສຳເລັດ: ວິດີໂອໃໝ່ຫຼິ້ນແບບສຽງປິດອັດຕະໂນມັດ (ຖ້າ browser ບລັອກ ຜູ້ໃຊ້ກົດຫຼິ້ນ), overlay ອັບເດດທຸກ frame ຂະນະຫຼິ້ນ, ຄ່າເລີ້ມຕົ້ນ 3 fps (ວິດີໂອ) ແລະ 0.4 s (ກ້ອງ). ກວດຄືນ: 237 backend + ruff, 131 frontend + lint/build. ຂໍ້ຈຳກັດ: ບໍ່ມີ tracking ລະຫວ່າງ frame; browser ອາດບລັອກ autoplay (ມີ fallback ກົດຫຼິ້ນ); ບໍ່ໄດ້ລັນກວດກ້ອງ/ວິດີໂອຈິງຄືນຫຼັງປ່ຽນ default (ການວັດແທກ NFR-013/014 ຕ້ອງເຮັດໃໝ່ຖ້າຕ້ອງການຫຼັກຖານ). ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 27 — ສາມໜ້າຕໍ່ເມນູ ແລະ ການຄົ້ນຫາປະຫວັດ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້: ແຕ່ລະເມນູ Analyze/Video/Camera ແຍກເປັນ 3 ໜ້າ (ລາຍການ + ຄົ້ນຫາ + ປຸ່ມໃໝ່ → ສ້າງໃໝ່ → ລາຍລະອຽດ + ລຶບ + ກັບໄປລາຍການ). ການຄົ້ນຫາເປັນຝັ່ງ backend (`query?`).

- [x] **T-117** ຮ່າງຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-045/FR-046, US-027/US-028, A-20, E-66..E-69, §2.17, §6.17; AD-32/AD-33, §1.2.5 ເສັ້ນທາງ 3 ໜ້າ/ເມນູ, ຕາຕະລາງ `query?` ໃນ API #3/#17/#26, component/view rows, ໝາຍເຫດ, ຄວາມສ່ຽງ ແລະ Phase 27.
  ສຳເລັດເມື່ອ: ເອກະສານສອດຄ່ອງ ແລະ ຖືກກວດທົບ; ບໍ່ມີການປ່ຽນໂຄດ.
  ສຳເລັດ (2026-12-14): `requirements.md` ເພີ່ມ §2.17 (FR-045/046), US-027/028, A-20, E-66..E-69 ແລະ §6.17; `architecture.md` ເພີ່ມ AD-32/AD-33, §1.2.5 (ເສັ້ນທາງ `/analyze`, `/analyze/new`, `/analyses/:id`, `/video`, `/video/new`, `/video/:id`, `/camera`, `/camera/new`, `/camera/sessions/:id`), ອັບເດດ view rows, `query?` ໃນ #3/#17/#26, ໝາຍເຫດ ແລະ ຄວາມສ່ຽງ; ບໍ່ມີການປ່ຽນໂຄດ. (ພົບ AD-27 ຫາຍໄປກ່ອນໜ້າ ແລະ ໄດ້ກູ້ຄືນໃນ T-117.)
- [x] **T-118** Backend: ເພີ່ມ query param `query?` (trim, ≤ 100) ໃນ `GET /analyses`, `GET /video-analyses`, `GET /camera/sessions`; ກັ່ນຕອງ `original_filename`/`camera_sessions.name` ແບບ case-insensitive substring + escape `%`/`_`; `total` ນັບຕາມ query; ທົດສອບ.
  ສຳເລັດເມື່ອ: ການທົດສອບຜ່ານ (case, ຊ່ອງວ່າງ, wildcard literal, ບໍ່ພົບ, pagination + query); ບໍ່ມີ query = ພຶດຕິກຳເດີມ.
  ສຳເລັດ (2026-12-14): `app/utils/search.py` (`normalize_query` trim/blank/≤100 → 422, `like_pattern` escape `%`/`_`/`\\`); `analysis_service.list_analyses`, `video_analysis_service.list_video_analyses`, `CameraSessionManager.history` ຮັບ `query?` ແລະ ກັ່ນຕອງ `original_filename`/`coalesce(camera_sessions.name,'')` ດ້ວຍ `ilike(..., escape='\\')` ທັງ rows ແລະ total; API #3/#17/#26 ຮັບ `query` param. ທົດສອບໃໝ່ `tests/api/test_search.py` (case/trim/blank, `%`/`_` literal, ບໍ່ພົບ, pagination+query, query > 100 → 422, ວິດີໂອ, session ກ້ອງ). **241 backend ຜ່ານ**, ruff ສະອາດ. UI ເປັນ T-119.
- [x] **T-119** UI: ແຍກ Analyze/Video/Camera ເປັນ view ລາຍການ, ສ້າງໃໝ່ ແລະ ລາຍລະອຽດ (ເສັ້ນທາງໃນ §1.2.5), ປຸ່ມ "ໃໝ່"/"ກັບໄປລາຍການ"/"ລຶບ", ຊ່ອງຄົ້ນຫາ + ປຸ່ມຄົ້ນຫາ (Enter ໄດ້), ຈັດການປຸ່ມ "ສືບຕໍ່" ກ້ອງ (continue → `/camera/new`), ເນັ້ນເມນູຕາມ section, ຮັກສາ `/analyses/:id`; ອັບເດດ/ເພີ່ມ tests, lint, build.
  ສຳເລັດເມື່ອ: 3 ໜ້າເຮັດວຽກກັບ API stub; ການທົດສອບ frontend, lint ແລະ build ຜ່ານ.
  ສຳເລັດ (2026-12-14): ສ້າງ view ໃໝ່ `AnalyzeListView`, `AnalyzeNewView`, `VideoListView`, `VideoNewView`, `VideoDetailView`, `CameraListView`, `CameraNewView`, `CameraDetailView` + `HistorySearch` (ຟອມຄົ້ນຫາ + ປຸ່ມ, Enter); `api/analyses.ts`, `api/videos.ts`, `api/camera.ts` ສົ່ງ `query`; router ເພີ່ມ 9 ເສັ້ນທາງ `/analyze`(list), `/analyze/new`, `/analyses/:id`, `/video`, `/video/new`, `/video/:id`, `/camera`, `/camera/new`, `/camera/sessions/:id`; Analyze/Video ອັບໂຫຼດສຳເລັດ → ໄປ detail (ວິດີໂອ `?autoplay=1`), ກ້ອງຢຸດ → ໄປ detail, ສືບຕໍ່ → `/camera/new`; ປຸ່ມ "ກັບໄປລາຍການ"/"ລຶບ" ຮັກສາ `q`; `AnalysisDetailView` ອັບເດດ back/delete; `App.vue` ເນັ້ນເມນູຕາມ section (ລວມ `/analyses/:id`, `/video/:id`, `/camera/sessions/:id`); `HomeView` ປຸ່ມ "ເລີ່ມວິເຄາະ" → `/analyze/new`. ເພີ່ມ `PagesFlow.spec.ts` (10 tests) + ອັບເດດ `App.spec.ts`/`HomeView.spec.ts`; **147 frontend ຜ່ານ**, lint/build ສະອາດ. ໝາຍເຫດ: ໄຟລ໌ເກົ່າ `AnalyzeView.vue`, `VideoView.vue`, `CameraView.vue` (ແລະ spec) ຍັງຢູ່ແຕ່ບໍ່ຖືກ route ແລ້ວ — ລໍຖ້າອະນຸຍາດລຶບ.
- [x] **T-120** ກວດກັບຂໍ້ມູນຈິງ/ບຣາວເຊີ ແລະ ທົບທວນໄລຍະທີ 27.
  ສຳເລັດເມື່ອ: ຫຼັກຖານຢູ່ `eval/results/t120_pages_check.txt` (ຄົ້ນຫາຈິງທັງສາມ API, ການນຳທາງ 3 ໜ້າ ແລະ ປຸ່ມໃນ browser, ລຶບ/ກັບໄປລາຍການ, ບໍ່ມີຂໍ້ມູນຊົ່ວຄາວຄ້າງ) ແລະ ການທົບທວນ PASS.
  ສຳເລັດ (2026-12-14): `frontend/e2e/t120-pages.spec.ts` (Chromium ກັບ backend/Vite ຈິງ, DB ຊົ່ວຄາວ) — ອັບໂຫຼດ → detail, ກັບໄປລາຍການ, ຄົ້ນຫາ `?q=t120`, ເປີດ detail, ລຶບ → ກັບລາຍການຮັກສາ q, Video/Camera list→new→back, ເນັ້ນເມນູ → `eval/results/t120_browser_check.json` 7/7 OK; `backend/scripts/t120_pages_check.py` ກັບ app/DB ຈິງ: ສ້າງ/ລຶບຂໍ້ມູນຊົ່ວຄາວ (3 ການວິເຄາະ, 2 ວິດີໂອ, 3 session) ແລະ ກວດ search (case, trim, escape `%`/`_`, blank, ບໍ່ພົບ, >100 → 422, ວິດີໂອ, session) — **18/18 PASS** → `eval/results/t120_pages_check.txt`. ລຶບ back-link class ໃຫ້ Video/Camera/Analyze new views ລະຫວ່າງ browser check.

**ການທົບທວນໄລຍະທີ 27 (2026-12-14): PASS.** T-117..T-120 ສຳເລັດ: ແຕ່ລະເມນູ Analyze/Video/Camera ມີ 3 ໜ້າ (ລາຍການ + ຄົ້ນຫາ + ໃໝ່ → ສ້າງໃໝ່ → ລາຍລະອຽດ + ລຶບ/ກັບໄປລາຍການ), ຄົ້ນຫາຝັ່ງ backend `query?` (ຊື່ໄຟລ້ອມ/ຊື່ session), `/analyses/:id` ຍັງໃຊ້ໄດ້. ກວດຄືນ: 241 ການທົດສອບ backend + ruff, 147 ການທົດສອບ frontend + lint/build; ກວດຈິງ **18/18 PASS**. ຂໍ້ຈຳກັດ: ຄົ້ນຫາຕາມຊື່ໄຟລ້ອມ/ຊື່ session ເທົ່ານັ້ນ (ບໍ່ມີຊື່ບຸກຄົນ/ວັນທີ/ໝວດ); ບໍ່ມີ pagination UI (ໂຫຼດ 100/50 ລາຍການ); ໄຟລ໌ເກົ່າ `AnalyzeView.vue`, `VideoView.vue`, `CameraView.vue` (+spec) ຍັງບໍ່ຖືກລຶບ (ລໍຖ້າອະນຸຍາດ); e2e suite ເກົ່າ `browser-check.spec.ts`/`demo*.spec.ts` ຂຽນຕາມການໃຊ້ໜ້າເດີມ (inline) ຍັງບໍ່ໄດ້ອັບເດດ — ຕ້ອງແກ້ຖ້າຈະລັນ E2E ທັງໝົດ. ຍັງບໍ່ໄດ້ commit.

---

## ໄລຍະທີ 28 — ໜ້າຫຼັກແບບກາດ ແລະ ອາະສິດ MIT (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-14 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້: ໜ້າຫຼັກເປັນກາດລິ້ງໄປແຕ່ລະເມນູ, footer ປ່ຽນເປັນ MIT License, ຍ້າຍຄຳປະກາດຈັນຍາບັນ (NFR-005) ໄປໜ້າ "ກ່ຽວກັບ" (ຜູ້ໃຊ້ເລືອກ).

- [x] **T-121** ໜ້າຫຼັກແບບກາດ + footer MIT License + LICENSE file + ຍ້າຍຄຳປະກາດຈັນຍາບັນໄປ About; ທົດສອບ/lint/build.
  ສຳເລັດເມື່ອ: ໜ້າຫຼັກມີກາດຄົບທຸກເມນູ; footer ລິ້ງ MIT License; ຈັນຍາບັນຢູ່ About; ການທົດສອບ/lint/build ຜ່ານ.
  ສຳເລັດ (2026-12-14): `HomeView.vue` ປ່ຽນເປັນກາດ 6 ອັນ (`/analyze`, `/video`, `/camera`, `/people`, `/settings`, `/about`); `App.vue` footer ສະແດງ `MIT License` ລິ້ງ `/LICENSE` + `© 2026 Visage contributors`; ເພີ່ມ `LICENSE` (MIT, 2026, Visage contributors) ແລະ `frontend/public/LICENSE`; `frontend/package.json` `"license": "MIT"`; ຄຳປະກາດຈັນຍາບັນຍ້າຍໄປ `AboutView.vue` (`.ethics`); ອັບເດດ `HomeView.spec.ts`, `App.spec.ts`, `AboutView.spec.ts`. **147 frontend ຜ່ານ**, lint/build ສະອາດ. **Phase 28 review PASS.**
- [x] **T-122** ປ່ຽນຄຳ "ຂີດຈຳກັດ" ເປັນ "Threshold" ສະເພາະບ່ອນໝາຍເຖິງ match threshold (SettingsView heading/description/aria-labels/validation, VideoDetail summary, Home Settings card); ບ່ອນອື່ນທີ່ໝາຍເຖິງ size/file limit ຍັງຄົງເດີມ. ອັບເດດ `SettingsView.spec.ts`. 34 tests ທີ່ກ່ຽວຂ້ອງຜ່ານ, lint/build ສະອາດ.

---

---

## ໄລຍະທີ 29 — ກ້ອງບຣາວເຊີ (ຫຼັງ MVP)

**ໝາຍເຫດ:** ເພີ່ມ 2026-12-16 ຕາມຄຳຂໍຂອງຜູ້ໃຊ້: ໃຊ້ກ້ອງຂອງຄອມພິວເຕີອື່ນທີ່ເປີດເວັບໃນ LAN ເປັນແຫຼ່ງກ້ອງທີ່ສາມ (`browser`), ດ້ວຍ secure-context flag ຢູ່ບຣາວເຊີຂອງຄອມພິວເຕີທີ່ເບິ່ງ.

- [x] **T-123** ຮ່າງຂໍ້ກຳນົດ ແລະ ການອອກແບບ: FR-047/FR-048, US-029, A-21, E-70..E-74, §2.18, §6.18; AD-34, §1.2.6, API #36, `CameraFrameOut`, component rows, `source` CHECK ລວມ `browser`, ຄວາມສ່ຽງ ແລະ Phase 29.
  ສຳເລັດ (2026-12-16): ອັບເດດ `docs/requirements.md`, `docs/architecture.md`, `docs/task.md`; ບໍ່ມີການປ່ຽນໂຄດໃນຂັ້ນນີ້.
- [x] **T-124** Backend: `source=browser` (manager ບໍ່ເປີດ stream/thread, `process_browser_frame` ໃຊ້ `_recognize` ຮ່ວມ), `POST /camera/sessions/{id}/frame` (multipart `frame` → `width/height/boxes`), migration rebuild CHECK ຂອງ `camera_sessions`, ທົດສອບ.
  ສຳເລັດ (2026-12-16): `models/camera.py`/`schemas/camera.py` ຮັບ `browser`; `camera_session_service.py` (`SOURCES`, `_attach_browser`, `process_browser_frame`, `_recognize`, `info` connected, ບໍ່ມີ PTZ); `api/v1/camera.py` endpoint `/sessions/{id}/frame`; `db/init_db.py` `_rebuild_camera_sessions_for_browser_source`; tests ໃໝ່ໃນ `tests/api/test_camera.py` (frame/overlay/first-sighting/continue/PTZ 400/unknown) ແລະ `tests/unit/test_init_db.py`; **244 backend ຜ່ານ**, ruff ສະອາດ.
- [x] **T-125** UI: ເພີ່ມແຫຼ່ງ "ກ້ອງບຣາວເຊີ" ໃນ `CameraNewView` (`getUserMedia`, `<video>`, ສົ່ງ frame ທຸກ ~0.4 s, SVG overlay, ຂໍ້ຄວາມເມື່ອບໍ່ມີສິດ/ບໍ່ມີກ້ອງ, ຢຸດ track ເມື່ອ stop/unmount, resume session browser), ປ້າຍແຫຼ່ງໃນ list/detail, types/api, tests.
  ສຳເລັດ (2026-12-16): `types/camera.ts` (`CameraFrameBox`, `CameraFrameResult`, `browser`); `api/camera.ts` `uploadBrowserFrame`; `CameraNewView.vue` ສົ່ງ frame ແລະ ແຕ້ມ SVG overlay, ບໍ່ມີ PTZ/config Reolink; `CameraListView.vue`/`CameraDetailView.vue` ສະແດງ "ກ້ອງບຣາວເຊີ"; test ໃໝ່ໃນ `PagesFlow.spec.ts`; **148 frontend ຜ່ານ**, lint/build ສະອາດ.
- [x] **T-126** ກວດກັບການທົດສອບອັດຕະໂນມັດ ແລະ ທົບທວນໄລຍະທີ 29.
  ສຳເລັດ (2026-12-16): backend 244 ການທົດສອບ + ruff; frontend 148 ການທົດສອບ + lint + build ຜ່ານ. ການກວດດ້ວຍກ້ອງຈິງຜ່ານ LAN ດ້ວຍ browser flag ໃຫ້ຜູ້ໃຊ້ທົດສອບ (ບໍ່ໄດ້ກວດໃນ session ນີ້).

---

## ການກວດການກວມຂໍ້ກຳນົດ

| ຂໍ້ກຳນົດ | ໜ້າວຽກ |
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
| FR-019, FR-020, FR-021 | T-071, T-072, T-073, T-074 |
| FR-022, FR-023, FR-024, FR-025 | T-076, T-077, T-078 |
| FR-026, FR-027, FR-028, FR-029 | T-081, T-082 |
| FR-030, FR-031 | T-085, T-086 |
| FR-032 | T-088 |
| FR-033 | T-090, T-091 |
| FR-034 | T-094, T-095 |
| FR-035, FR-036 | T-099, T-100, T-101 |
| FR-037, FR-038 | T-103, T-104, T-105 |
| FR-039, FR-040 | T-107, T-108, T-109 |
| FR-041 | T-111, T-113, T-114 |
| FR-042 | T-112, T-114 |
| FR-043 | T-115 |
| FR-044 | T-116 |
| FR-045, FR-046 | T-118, T-119, T-120 |
| FR-047, FR-048 | T-124, T-125, T-126 |
| NFR-001 | T-008, T-062 |
| NFR-002 | T-059, T-060, T-061 |
| NFR-004 | T-017, T-026, T-034 |
| NFR-005 | T-005, T-044, T-067 |
| NFR-006 | T-016, T-019, T-063, T-071 |
| NFR-007 | T-051, T-065 |
| NFR-008 | T-005, T-067 |
| NFR-009 | T-018, T-020 |
| NFR-010 | T-017, T-032, T-064 |
| NFR-011, NFR-012 | T-011, T-029, T-035, T-072 |
| NFR-013 | T-071, T-074 |
| NFR-014 | T-076, T-077, T-079 |
| NFR-015 | T-085, T-087 |
| NFR-016 | T-107, T-109 |
| NFR-017 | T-112, T-114 |
