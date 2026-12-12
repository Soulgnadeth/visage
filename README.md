# Visage

ແອັບພລິເຄຊັນເວັບສຳລັບກວດຈັບໜ້າ ແລະ ການຈຳແນກແບບປິດຊຸດ (ໂຄງການສຶກສາລະດັບປະລິນຍາໂທ).

Visage ກວດຈັບທຸກໜ້າໃນຮູບທີ່ອັບໂຫຼດ ແລ້ວພະຍາຍາມລະບຸຊື່ຂອງແຕ່ລະບຸກຄົນໂດຍການຈັບຄູ່ກັບຄັງຮູບທີ່ **ທ່ານ** ໄດ້ລົງທະບຽນໄວ້ (ຮູບອ້າງອິງຂອງບຸກຄົນທີ່ທ່ານເລືອກ). ຜູ້ໃດທີ່ບໍ່ໄດ້ລົງທະບຽນຈະຖືກລາຍງານເປັນ **ບໍ່ຮູ້ຈັກ**. ທຸກຢ່າງເຮັດວຽກຢູ່ໃນເຄື່ອງຂອງທ່ານເອງເທິງ CPU — ບໍ່ມີບໍລິການຄລາວ ແລະ ບໍ່ມີຖານຂໍ້ມູນຄົນດັງທີ່ຕິດມາພ້ອມ.

ເອກະສານອອກແບບ: [`docs/requirements.md`](docs/requirements.md),
[`docs/architecture.md`](docs/architecture.md), [`docs/task.md`](docs/task.md).

## ຄຸນສົມບັດ

- ອັບໂຫຼດ JPEG/PNG, ກວດຈັບໜ້າໄດ້ເຖິງ 50 ໜ້າ ແລະ ວາດກອບພ້ອມຊື່ ແລະ ຄະແນນ.
- ບຸກຄົນທີ່ລົງທະບຽນໄວ້ຈະຖືກຈັບຄູ່ດ້ວຍຄວາມຄ້າຍຄືງແບບໂຄຊິນທຽບກັບຮູບອ້າງອິງຂອງເຂົາເຈົ້າ; ຄົນອື່ນໆທັງໝົດຈະເປັນ "ບໍ່ຮູ້ຈັກ".
- ໝວດຂອງບຸກຄົນຈັດການໄດ້ໃນໜ້າການຕັ້ງຄ່າ (ເພີ່ມ, ປ່ຽນຊື່, ລຶບ — ລຶບບໍ່ໄດ້ຖ້າຍັງມີຄົນໃຊ້ຢູ່).
- ການຈັດການຄັງຮູບ: ສ້າງ/ແກ້ໄຂ/ລຶບບຸກຄົນ ແລະ ຮູບອ້າງອິງ.
- ຕິດປ້າຍໜ້າທີ່ບໍ່ຮູ້ຈັກ, ແກ້ໄຂປ້າຍທີ່ຜິດ, ຫຼື "ເພີ່ມເປັນຮູບອ້າງອິງ".
- ປະຫວັດການວິເຄາະທີ່ຜ່ານມາ (ເປີດຄືນ, ລຶບ) ແລະ ໜ້າການຕັ້ງຄ່າສຳລັບຂີດຈຳກັດການຈັບຄູ່.
- ເຮັດວຽກໃນເຄື່ອງທ້ອງຖິ່ນ, ໃຊ້ CPU ເທົ່ານັ້ນ, ຜູ້ໃຊ້ດຽວ. ຮູບ ແລະ embedding ບໍ່ເຄີຍອອກຈາກເຄື່ອງ.

## ຂໍ້ກຳນົດເບື້ອງຕົ້ນ

- **Python 3.11–3.12** (ທົດສອບກັບ CPython 3.12.13). ເວີຊັນ 3.13/3.14 ອາດບໍ່ມີ prebuilt wheel ສຳລັບບາງ dependency.
- **Node.js 20+ ແລະ npm** (ທົດສອບກັບ Node 24 / npm 11).
- **Windows ເທົ່ານັ້ນ:** MSVC C++ build tools — *Desktop development with C++* ໃນ Visual Studio — ເພາະ `insightface` ຕ້ອງຄອມໄພລ໌ Cython extension.
- Git.

## ເລີ່ມຕົ້ນຢ່າງໄວ (5 ຄຳສັ່ງ)

Windows PowerShell (ລັນຄຳສັ່ງທີ 4 ແລະ 5 ໃນເທີມິນະນະແຍກກັນ):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r backend/requirements.txt
cd frontend; npm install; cd ..
cd backend; ..\.venv\Scripts\python -m uvicorn app.main:app --port 8000
cd frontend; npm run dev
```

macOS / Linux (ຄຳສັ່ງທີ 4 ແລະ 5 ໃນເທີມິນະນະແຍກກັນ):

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
(cd frontend && npm install)
(cd backend && ../.venv/bin/python -m uvicorn app.main:app --port 8000)
(cd frontend && npm run dev)
```

ເປີດ <http://localhost:5173>. Vite dev server ສົ່ງຕໍ່ `/api` ແລະ `/media`
ໄປຫາ backend ຢູ່ພອດ 8000.

ການຕັ້ງຄ່າເສີມ: ຄັດລອກ `backend/.env.example` ໄປເປັນ `backend/.env` ເພື່ອປ່ຽນ
ເສັ້ນທາງ DB/storage, ຂີດຈຳກັດການອັບໂຫຼດ, ຊື່ໂມເດລ ຫຼື CORS origin. ຄ່າເລີ່ມຕົ້ນ
ໃຊ້ໄດ້ກັບ localhost.

## ຟອນ

UI ໃຊ້ **Noto Serif Lao** ເປັນຟອນຫຼັກ (ມາພ້ອມກັບແອັບ, ຢູ່ `frontend/public/fonts/noto-serif-lao/`),
ຮອງລົງມາດ້ວຍ **Phetsarath OT** ເມື່ອຟອນນີ້ຕິດຕັ້ງໃນລະບົບ, ແລ້ວ **Times New Roman** ແລະ
**Noto Sans Lao** ສຳລັບ glyph ທີ່ຂາດ. ການສະແດງຜົນບໍ່ຕ້ອງການອິນເຕີເນັດ. ຟອນ Noto ຢູ່ພາຍໃຕ້
SIL Open Font License 1.1 (`frontend/public/fonts/noto-serif-lao/OFL.txt` ແລະ
`frontend/public/fonts/noto-sans-lao/OFL.txt`).

## ການດາວໂຫຼດໂມເດລ

ເມື່ອເລີ່ມ backend ຄັ້ງທຳອິດ InsightFace ຈະດາວໂຫຼດຊຸດໂມເດລ `buffalo_s`
(SCRFD-500M detector + MobileFaceNet recogniser) ໄປໄວ້ທີ່
`%USERPROFILE%\.insightface\models\` (Windows) ຫຼື `~/.insightface/models/`
(macOS/Linux). ຕ້ອງໃຊ້ອິນເຕີເນັດໜຶ່ງຄັ້ງ ແລະ ເຮັດໃຫ້ການເລີ່ມຄັ້ງທຳອິດຊັກລົງ; ຫຼັງຈາກນັ້ນ
ໂມເດລຈະຖືກແຄຊ ແລະ ໃຊ້ແບບອອບລາຍ. ຖ້າໂມເດລໂຫຼດບໍ່ໄດ້, endpoint
`/api/v1/health` ຈະລາຍງານວ່າໂມເດລບໍ່ພ້ອມ ແລະ ການອັບໂຫຼດຈະລົ້ມເຫຼວ
ພ້ອມຂໍ້ຄວາມທີ່ຊັດເຈນ.

## ຜູ້ຈັດການດຽວ

ລັນ Uvicorn **ພຽງໜຶ່ງ** worker. ດັດຊະນີຄັງຮູບຖືກແຄຊໃນຫນ່ວຍຄວາມຈຳຂອງ process ແລະ
ຖືກເຮັດໃຫ້ໃໝ່ເມື່ອບຸກຄົນ ຫຼື ຮູບອ້າງອິງປ່ຽນ; ຫາກໃຊ້ຫຼາຍ worker ແຕ່ລະ worker
ຈະມີແຄຊຂອງຕົນເອງ ແລະ ອາດສົ່ງຜົນຈັບຄູ່ທີ່ເກົ່າ. ຫ້າມໃຊ້ `--workers`.

## ວິດີໂອ

ໜ້າ **ວິດີໂອ** (`/video`) ຮັບ MP4, WebM ຫຼື MOV ຄວາມຍາວ **≤ 30 ວິນາທີ** ແລະ
ຂະໜາດ ≤ 100 MB. ລະບົບສຸ່ມ frame ທຸກໆ **1 ວິນາທີ**, ກວດຫາ ແລະ ຈັບຄູ່ແຕ່ລະ
frame ກັບຄັງຮູບ, ແລ້ວສະຫຼຸບຕໍ່ບຸກຄົນ (ຈຳນວນ frame ທີ່ເຫັນ, ຄະແນນສູງສຸດ ແລະ
ໄລຍະເວລາ). ວິດີໂອ 9 ວິນາທີ (9 frame) ໃຊ້ເວລາ ~1.7 ວິນາທີ ໃນການທົດສອບຈິງ;
ວິດີໂອ 30 ວິນາທີ ຈະຊ້າກວ່ານັ້ນຕາມຄວາມລະອຽດ ແລະ ຈຳນວນໜ້າ. ຜົນເປັນ
**ສະຫຼຸບ** — ບໍ່ມີກອບເທິງວິດີໂອ ແລະ ບໍ່ມີວິດີໂອທີ່ຕິດປ້າຍ; ສຽງຖືກລະເວັ້ນ
(ເກັບໄຟລ໌ເດີມໄວ້ຫຼິ້ນ). ຫຼັກຖານ: `eval/results/t074_video_check.txt`.

## ກ້ອງ (ວິດີໂອສົດ)

ໜ້າ **ກ້ອງ** (`/camera`) ເຊື່ອມຕໍ່ກັບ Reolink E1 Pro ຢູ່ LAN ດຽວກັນ ແລະ ສະແດງ
ວິດີໂອສົດ (MJPEG, sub stream 896×512 @ 10 fps). ກົດ **ເລີ່ມ session** ເພື່ອ
ເລີ່ມການຈຳແນກ: ລະບົບກວດຫາ ແລະ ຈັບຄູ່ທຸກໆ ~1 ວິນາທີ ແລ້ວອັບເດດລາຍຊື່ຜູ້ທີ່
ພົບໃນ session (ຊື່, ຈຳນວນຄັ້ງທີ່ເຫັນ, ເວລາທຳອິດ/ລ່າສຸດ, ຄະແນນ). ແຕ່ລະຄົນຖືກ
ບັນທຶກ **ໜຶ່ງແຖວຕໍ່ session** — ບໍ່ແມ່ນແຖວຕໍ່ frame. ຄົນນອກຄັງສະແດງເປັນ
"ບໍ່ຮູ້ຈັກ" ແລະ **ບໍ່ຖືກບັນທຶກ**; **ບໍ່ມີຮູບໃບໜ້າໃດໆ ຖືກເກັບ**.

ແຕ່ລະຄົນທີ່ຖືກຈຳແນກມີ **ຮູບຕັດຄະແນນສູງສຸດ** ໜຶ່ງຮູບຕໍ່ session (ແທນເມື່ອຄະແນນດີຂຶ້ນ;
Unknown ບໍ່ເກັບ) ແລະ ສະແດງເປັນ thumbnail; ຄລິກ thumbnail ເພື່ອເປີດ **frame ເຕັມ**
ຂອງກ້ອງໃນແທັບໃໝ່ (frame ເຕັມອາດມີຄົນອື່ນຢູ່ພາບຫຼັງ). ໃສ່ **ຊື່ session** ໄດ້ຕອນເລີ່ມ (ບໍ່ບັງຄັບ). ໜ້າສະແດງ **ປະຫວັດ session**;
ກົດ "ສືບຕໍ່" ເທິງ session ທີ່ຢຸດແລ້ວ ເພື່ອເປີດ session ເດີມຄືນ (ບຸກຄົນເດີມຄົງ
`first_seen` ແລະ `sightings`/`last_seen` ສືບຕໍ່), ລຶບ session ທີ່ຢຸດແລ້ວໄດ້
(ຢືນຢັນກ່ອນ; ລຶບສະເພາະປະຫວັດ session, ບຸກຄົນໃນຄັງຮູບຍັງຄົງຢູ່), ແລະ ດາວໂຫຼດ **CSV** ຕໍ່ session
(UTF-8 + BOM, ເປີດໃນ Excel ໄດ້; ບໍ່ມີ Unknown). CSV ມີຊື່ບຸກຄົນ ແລະ ຖືກ
ດາວໂຫຼດໃນເຄື່ອງເທົ່ານັ້ນ.

ລູກສອນ pan/tilt ເຮັດວຽກຜ່ານ ONVIF (ກົດຄ້າງ ຫຼື ຄີ ← ↑ → ↓ ຂະນະ session active;
ປຸ່ມທີ່ກົງກັນຈະຖືກເນັ້ນ): ກົດຄ້າງເພື່ອເຄື່ອນ ແລະ ປ່ອຍເພື່ອຢຸດ;
ການຢຸດ session ຈະສົ່ງ `Stop` ແລະ ປ່ອຍກ້ອງ. ເປີດ **RTSP** ແລະ **ONVIF** ໃນ app
ຂອງ Reolink (Settings → Network → Advanced → Port Settings) ແລ້ວຕັ້ງ IP, ຜູ້ໃຊ້
ແລະ ລະຫັດຜ່ານທີ່ໜ້າ **ການຕັ້ງຄ່າ** (`/settings#camera`); ໜ້າກ້ອງສະແດງ
ສະຫຼຸບ + ລິ້ງໄປແກ້ໄຂ (ຫຼື ໃສ່ `VISAGE_CAMERA_*` ໃນ `backend/.env` ເປັນ
ຄ່າເລີ່ມຕົ້ນ). ລະຫັດຜ່ານຖືກເກັບໃນ DB ແລະ ບໍ່ຖືກສົ່ງກັບ ຫຼື log. ໃນການກວດກັບກ້ອງຈິງ 90 ວິນາທີ: ຈຳແນກໄດ້
1 ຄົນ (81 ຄັ້ງ, ຄະແນນ 0.68), MJPEG 10.2 fps, ຢຸດ session 188 ms; ພົບ "ບໍ່ຮູ້ຈັກ"
13 ຄັ້ງ ແຕ່ບໍ່ຖືກບັນທຶກ ແລະ ບໍ່ມີໄຟລ໌ໃໝ່. ໃນການກວດຊື່/ສືບຕໍ່/CSV: ສ້າງ session
ຊື່ "T-083 check", CSV 1 ແຖວ (BOM/header ຖືກຕ້ອງ), ຢຸດ 1.17 s, ສືບຕໍ່ໄດ້
(sightings 1→2, `first_seen` ຄົງ), ຢຸດຄັ້ງທີສອງ 1.12 s. ຫຼັກຖານ:
`eval/results/t079_camera_check.txt` ແລະ `eval/results/t083_camera_named_check.txt`.

## ການຕັ້ງຄ່າ

ຕົວແປສະພາບແວດລ້ອມ (prefix `VISAGE_`, ໂຫຼດຈາກ `backend/.env`):

| ຕົວແປ | ຄ່າເລີ່ມຕົ້ນ | ຈຸດປະສົງ |
|---|---|---|
| `VISAGE_DB_PATH` | `storage/visage.db` | ຖານຂໍ້ມູນ SQLite (ອ້າງອີງຈາກ `backend/`) |
| `VISAGE_STORAGE_DIR` | `storage` | ໄຟລ໌ຮູບ (ອ້າງອີງຈາກ `backend/`) |
| `VISAGE_MAX_UPLOAD_MB` | `10` | ຂີດຈຳກັດຂະໜາດການອັບໂຫຼດ |
| `VISAGE_MAX_FACES` | `50` | ຈຳນວນໜ້າທີ່ບັນທຶກຕໍ່ການວິເຄາະ (ສ່ວນທີ່ເຫຼືອຖືກລາຍງານວ່າຂ້າມໄປ) |
| `VISAGE_MAX_VIDEO_MB` | `100` | ຂີດຈຳກັດຂະໜາດວິດີໂອ (MB) |
| `VISAGE_MAX_VIDEO_SECONDS` | `30` | ຄວາມຍາວວິດີໂອສູງສຸດ (ວິນາທີ) |
| `VISAGE_VIDEO_SAMPLE_FPS` | `1` | ຈຳນວນ frame ທີ່ວິເຄາະຕໍ່ວິນາທີ |
| `VISAGE_MODEL_NAME` | `buffalo_s` | ຊຸດໂມເດລ InsightFace |
| `VISAGE_CORS_ORIGIN` | `http://localhost:5173` | origin ຂອງ frontend ທີ່ອະນຸຍາດ |
| `VISAGE_CAMERA_IP` | – | IP ຂອງກ້ອງໃນ LAN |
| `VISAGE_CAMERA_USER` | – | ຊື່ຜູ້ໃຊ້ກ້ອງ |
| `VISAGE_CAMERA_PASSWORD` | – | ລະຫັດຜ່ານກ້ອງ (ຢູ່ `.env` ເທົ່ານັ້ນ) |
| `VISAGE_CAMERA_RTSP_PORT` | `554` | ພອດ RTSP |
| `VISAGE_CAMERA_RTSP_PATH` | `/h264Preview_01_sub` | ເສັ້ນທາງ sub stream |
| `VISAGE_CAMERA_ONVIF_PORT` | `8000` | ພອດ ONVIF |
| `VISAGE_CAMERA_DETECT_INTERVAL_SECONDS` | `1.0` | ໄລຍະຫ່າງລະຫວ່າງການຈຳແນກ |
| `VISAGE_CAMERA_JPEG_WIDTH` | `640` | ຄວາມກວ້າງຂອງ frame MJPEG |
| `VISAGE_CAMERA_PTZ_SPEED` | `0.6` | ຄວາມໄວ pan/tilt ເລີ່ມຕົ້ນ (0–1) |

`VISAGE_CAMERA_IP/USER/PASSWORD` ເປັນພຽງຄ່າເລີ່ມຕົ້ນ; ສາມາດແກ້ໄດ້ຈາກໜ້າ
"ກ້ອງ" (ເກັບໃນ DB ທ້ອງຖິ່ນ). ລະຫັດຜ່ານເປັນ **write-only** — API ຈະສົ່ງກັບພຽງ
`password_set`, ບໍ່ເຄີຍສົ່ງລະຫັດຜ່ານຫຼື log ມັນ.

ຂີດຈຳກັດການຈັບຄູ່ຖືກເກັບໃນຖານຂໍ້ມູນ (ຄ່າເລີ່ມຕົ້ນ **0.40**) ແລະ ແກ້ໄຂໄດ້
ໃນໜ້າການຕັ້ງຄ່າ. ມັນໃຊ້ກັບການວິເຄາະໃໝ່ເທົ່ານັ້ນ; ການວິເຄາະທີ່ຜ່ານມາຍັງຄົງ
ຂີດຈຳກັດທີ່ບັນທຶກໄວ້ຕອນນັ້ນ.

## ການທົດສອບ

```bash
cd backend && pytest            # 213 backend tests (fake face engine)
cd frontend && npm test         # 118 component/unit tests
cd frontend && npx playwright install chromium firefox
cd frontend && npm run test:e2e # 42 UI checks in Chromium, Edge and Firefox
```

ຊຸດ E2E ຈະເລີ່ມ backend ຂອງຕົນເອງ (DB/storage ຊົ່ວຄາວ) ແລະ Vite ຢູ່ພອດ
5175 ດ້ວຍໂມເດລຈິງ; ຕ້ອງມີຮູບໃນ `eval/data`.

## ການປະເມີນຜົນ

- `eval/ground_truth.json` — 3 ຕົວຕົນທີ່ລົງທະບຽນ (Obama, Biden, Merkel),
  ຮູບທົດສອບ 6 ຮູບ, ຕົວຕົນຂອງທຸກໜ້າ (`__unknown__` = ບໍ່ໄດ້ລົງທະບຽນ).
- `eval/results/t060_evaluation.txt` — detection recall 1.000 (7/7), rank-1
  0.800 ທີ່ຂີດຈຳກັດ 0.45 (ຮູບໃສ່ແວ່ນກັນແດດໄດ້ຄະແນນ 0.422); ບໍ່ມີການຮັບຜິດ
  (false accept). ການກວາດຄ່າສົມບູນໃນຊ່ວງ 0.30–0.40.
- `eval/results/t061_threshold_choice.txt` — ເຫດຜົນທີ່ຄ່າເລີ່ມຕົ້ນເປັນ **0.40**.
- `eval/results/t062_performance.txt` — ຮູບ 12 MP ທີ່ມີ 1/5/20 ໜ້າ:
  ຄ່າມັດທະຍົມ end-to-end 0.87 / 0.78 / 1.30 ວິນາທີ (ຕ່ຳກວ່າ 10 ວິນາທີຫຼາຍ).
- `eval/results/t074_video_check.txt` — ວິດີໂອ 9 ວິນາທີ (3 ຕົວຕົນ): Obama
  ເຫັນ 3/9 frame (ຄະແນນ 0.5675), Biden 3/9 (0.4322), ຄົນບໍ່ລົງທະບຽນ 3/9 ເປັນ
  "ບໍ່ຮູ້ຈັກ"; ບໍ່ມີການຈັບຄູ່ຜິດກັບ Merkel; ການວິເຄາະ 1.7 ວິນາທີ.
- `eval/results/t079_camera_check.txt` — session ກ້ອງຈິງ 90 ວິນາທີ: ຈຳແນກຄົນ
  ໃນຄັງ 1 ຄົນ (81 ຄັ້ງ, ຄະແນນສູງສຸດ 0.676), "ບໍ່ຮູ້ຈັກ" 13 ຄັ້ງ ແຕ່ **0 ແຖວ**
  ຖືກບັນທຶກ, MJPEG 10.2 fps, ຢຸດ session 188 ms, ບໍ່ມີໄຟລ໌ໃໝ່ (ບັນທຶກ ID ເທົ່ານັ້ນ).
- `eval/results/t083_camera_named_check.txt` — session ຊື່ "T-083 check": ຈຳແນກ 1 ຄົນ,
  CSV 1 ແຖວ (BOM/header ຖືກຕ້ອງ, ບໍ່ມີ Unknown), ຢຸດ 1.17 s, ສືບຕໍ່ session ໄດ້
  (sightings 1→2, `first_seen` ຄົງ), ຢຸດຄັ້ງທີສອງ 1.12 s, ບໍ່ມີໄຟລ໌ໃໝ່.
- `eval/results/t087_camera_config_check.txt` — ກວດ config ກັບ app/ກ້ອງຈິງ: GET ບໍ່ມີ
  password, PUT write-only, start ດ້ວຍຄ່າທີ່ບັນທຶກ, 409 ຂະນະ active, ແກ້ໄດ້ຫຼັງ stop
  — **7/7 PASS**. `eval/results/t087_keyboard_check.json` — ລູກສອນໃນ Chromium: ເນັ້ນປຸ່ມ
  ແລະ ສົ່ງ start/stop ຢ່າງລະ 1 ຄັ້ງ — PASS.
- `eval/results/t092_camera_crop_check.txt` — ຮູບຕັດກັບກ້ອງຈິງ: 1 ຮູບຕໍ່ຄົນ, JPEG 200,
  ຄະແນນດີຂຶ້ນແລ້ວຮູບຖືກແທນ, ລຶບ session ລຶບໄຟລ໌ (media 404) — **7/7 PASS**.
- `eval/results/t096_camera_frame_check.txt` — crop + frame ກັບກ້ອງຈິງ: crop 191×268,
  frame 896×512, 2 ໄຟລ໌ຕໍ່ຄົນ, ຄະແນນດີຂຶ້ນແລ້ວແທນທັງສອງ, ລຶບ session ລຶບທັງສອງ —
  **8/8 PASS**.
- `eval/results/t101_category_check.txt` — ໝວດກັບຂໍ້ມູນຈິງ: ສ້າງ/ໃຊ້/ປ່ຽນຊື່ໄດ້,
  ລຶບຂະນະມີຄົນໃຊ້ຖືກບລັອກ (409 `CATEGORY_IN_USE`), ລຶບຂໍ້ມູນຊົ່ວຄາວຄົບ — **7/7 PASS**.
- `backend/scripts/evaluate.py` — ຄິດໄລ່ຄ່າ metric ຄືນ;
  `eval/README.md` ບັນທຶກແຫຼ່ງທີ່ມາ ແລະ ອາະສິດຂອງທຸກຮູບ.

ຊຸດປະເມີນຜົນມີຂະໜາດນ້ອຍ (7 ໜ້າ), ດັ່ງນັ້ນອັດຕາທີ່ລາຍງານເປັນພຽງຕົວຊີ້ບອກ,
ບໍ່ແມ່ນການຮັບປະກັນ.

## ຂໍ້ຈຳກັດ

- **ປິດຊຸດເທົ່ານັ້ນ.** ລະບຸໄດ້ສະເພາະບຸກຄົນທີ່ທ່ານລົງທະບຽນໄວ້; ໜ້າທີ່ຢູ່ນອກ
  ຄັງຮູບຈະເປັນ "ບໍ່ຮູ້ຈັກ" ແລະ ຈະບໍ່ມີການເດົາ.
- **ໜ້າທີ່ນ້ອຍ, ມົວ, ຂ້າງ, ປິດໜ້າ ຫຼື ໃສ່ແວ່ນກັນແດດ** ອາດຖືກກວດພາດ ຫຼື ໄດ້ຄະແນນ
  ຕ່ຳ; ບໍ່ມີການຈັດການພິເສດ (E-03).
- **ຄົນທີ່ໜ້າຄ້າຍກັນ, ຍາດພີ່ນ້ອງ, ຝາແຝດ, ຄວາມແກ່ ຫຼື ເດັກນ້ອຍ** ອາດເຮັດໃຫ້
  ຈັບຄູ່ຜິດ (E-13).
- **ຮູບຂອງຮູບ, ໂປສເຕີ ຫຼື ໜ້າຈໍ** ບໍ່ຖືກກວດພົບວ່າເປັນການປອມ; ບໍ່ມີການກວດສອບ
  ຊີວິດ (liveness) (E-14).
- **ຂີດຈຳກັດ (0.40)** ຖືກເລືອກຈາກຊຸດນ້ອຍ; ກັບຄັງຮູບອື່ນ ຄາດວ່າຈະມີການຈັບຄູ່ຜິດ
  ຫຼາຍຂຶ້ນ (ຖ້າຕ່ຳລົງ) ຫຼື ພາດຫຼາຍຂຶ້ນ (ຖ້າສູງຂຶ້ນ).
- **ອະນຸຍາດໃຫ້ມີຂໍ້ມູນຊ້ຳ** — ຮູບອ້າງອິງດຽວກັນສາມາດຖືກເພີ່ມສອງຄັ້ງ
  (E-07), ແລະ ການວິເຄາະທີ່ຜ່ານມາຈະບໍ່ຖືກຄິດໄລ່ຄືນເມື່ອຄັງຮູບ ຫຼື ຂີດຈຳກັດ
  ປ່ຽນ (E-12).
- **ບັນທຶກໄດ້ສູງສຸດ 50 ໜ້າ** ຕໍ່ການວິເຄາະ; UI ຈະລາຍງານຈຳນວນທີ່ຖືກຂ້າມ (E-02).
- **ການອັບໂຫຼດຮູບອ້າງອິງ** ຖືກກວດສອບດ້ວຍການ decode ແລະ ຂີດຈຳກັດ 50 MP ແຕ່
  ບໍ່ມີຂີດຈຳກັດຂະໜາດເປັນ MB (ການອັບໂຫຼດຮູບວິເຄາະມີ).
- **ວິດີໂອຖືກສຸ່ມ 1 frame/ວິນາທີ** — ການປາກົດຕົວສັ້ນໆ ຫຼື ການເຄື່ອນໄຫວໄວ
  ອາດຖືກພາດ; ວິດີໂອຍາວ > 30 s ຖືກປະຕິເສດ (E-18, E-20, A-11).
- **ຜົນວິດີໂອເປັນສະຫຼຸບ** — ບໍ່ມີກອບ/tracking ເທິງວິດີໂອ, ບໍ່ມີການສົ່ງອອກວິດີໂອ
  ທີ່ຕິດປ້າຍ; ສຽງບໍ່ຖືກຈັດການ ແລະ ໄຟລ໌ເດີມຖືກເກັບໄວ້ຫຼິ້ນ (E-21).
- **ວິດີໂອ ≤ 30 s ແລະ ≤ 100 MB** — ຄຳຮ້ອງຂໍເປັນ synchronous; ວິດີໂອຍາວກວ່າ
  ຫຼື ໃຫຍ່ກວ່າຖືກປະຕິເສດພ້ອມຂໍ້ຄວາມ (NFR-013).
- **ກ້ອງ:** ໜຶ່ງ session ໃນເວລາດຽວ, LAN ດຽວ, sub stream 10 fps; ຕ້ອງເປີດ RTSP ແລະ
  ONVIF ໃນກ້ອງ. ການຈຳແນກທຸກໆ ~1 s ອາດພາດການຜ່ານໄວໆ; ONVIF ບໍ່ມີ home/position
  feedback ດັ່ງນັ້ນຖ້າກ້ອງຖືກເຄື່ອນຜິດ ຕ້ອງກັບໄປຕັ້ງດ້ວຍ app ຂອງ Reolink.
- **Localhost, ຜູ້ໃຊ້ດຽວ, ບໍ່ມີການພິສູດຕົວຕົນ** — ຫ້າມເປີດເຊີບເວີອອກສູ່
  ເຄືອຂ່າຍ (NFR-006).
- **ການພົດພາ:** Windows, macOS ແລະ Linux ທີ່ມີ Python 3.11+ ແລະ Node 20+;
  Windows ຕ້ອງມີ MSVC C++ toolset ເພື່ອສ້າງ `insightface`.

## ປະກາດດ້ານຈັນຍາບັນ (NFR-005)

Visage ເປັນໂຄງການທາງວິຊາການສຳລັບໃຊ້ໃນເຄື່ອງທ້ອງຖິ່ນໂດຍຜູ້ໃຊ້ດຽວ. ມັນຈຳແນກສະເພາະ
ບຸກຄົນທີ່ທ່ານໄດ້ລົງທະບຽນຮູບອ້າງອິງໄວ້ໃນຄັງຮູບຂອງຕົນເອງ; ຄົນອື່ນໆຈະສະແດງເປັນ "ບໍ່ຮູ້ຈັກ".
ຮູບອ້າງອິງຕ້ອງໄດ້ມາຢ່າງຖືກກົດໝາຍ ແລະ ໃຊ້ດ້ວຍຄວາມຍິນຍອມຂອງຜູ້ທີ່ຢູ່ໃນຮູບ. ບໍ່ມີ
ຖານຂໍ້ມູນຄົນດັງທີ່ຕິດມາພ້ອມ ແລະ ແອັບບໍ່ໄດ້ຂູດເອົາຮູບຈາກເວັບ. ຮູບ ແລະ embedding ທັງໝົດ
ຢູ່ໃນເຄື່ອງນີ້ ແລະ ບໍ່ເຄີຍຖືກສົ່ງໄປບໍລິການພາຍນອກ. ການລຶບການວິເຄາະ ຫຼື ບຸກຄົນ
ຈະລຶບໄຟລ໌ທີ່ກ່ຽວຂ້ອງອອກຈາກດິສ.

## ໂຄງສ້າງບໍລິເວນ

```
backend/     FastAPI app, SQLite models, face engine, scripts (evaluate,
             cleanup_orphans, spikes), tests
frontend/    Vue 3 + TypeScript app, API modules, Pinia stores, Playwright suite
docs/        requirements, architecture and task list
eval/        evaluation images (git-ignored), ground truth, README, results
storage/     runtime data, created on first start (git-ignored)
```
