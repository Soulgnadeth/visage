# Visage

Face detection and closed-set recognition web app (master's study project).

Visage detects every face in an uploaded photo and tries to name each person by
matching it against a gallery **you** enrolled (reference photos of people you
choose). Anyone not enrolled is reported as **Unknown**. Everything runs
locally on your CPU — no cloud service, no built-in celebrity database.

Design documents: [`docs/requirements.md`](docs/requirements.md),
[`docs/architecture.md`](docs/architecture.md), [`docs/task.md`](docs/task.md).

> This README section is a v0.1 draft (T-005); it is finished in Phase 10.

## Prerequisites

- **Python 3.11+** (tested with CPython 3.12.13)
- **Node.js 20+ and npm** (tested with Node 24 / npm 11)
- **Windows only:** the MSVC C++ build tools — *Desktop development with C++*
  in Visual Studio (the `insightface` package compiles a Cython extension at
  install time)
- Git

## Setup and run

Run from the repository root:

```bash
# 1) Python virtual environment and backend dependencies
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt

# 2) Configuration (optional — defaults work for localhost)
cp backend/.env.example backend/.env # Windows: copy backend\.env.example backend\.env

# 3) Frontend dependencies
cd frontend && npm install && cd ..

# 4) Backend API — single worker, port 8000 (new terminal)
cd backend && uvicorn app.main:app --reload --port 8000

# 5) Frontend dev server — http://localhost:5173 (another terminal)
cd frontend && npm run dev
```

On first backend start InsightFace downloads its model pack (~hundreds of MB);
startup is slower until the download completes. The model is cached locally
afterwards.

## Ethics notice (draft for the UI, NFR-005)

Visage is an academic project for local, single-user use. It recognizes only
people whose reference photos you have enrolled in your own gallery; everyone
else is shown as "Unknown". Reference photos must be obtained lawfully and used
with the consent of the people shown. There is no built-in celebrity database
and the app does not scrape the web for photos. All images and embeddings stay
on this machine and are never sent to an external service.
