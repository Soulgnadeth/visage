# Visage — Requirements Specification (MVP)

| Item | Value |
|---|---|
| Project | Visage — multi-face detection and recognition web app |
| Context | Master's degree computer vision study project |
| Stack | Vue 3 (frontend), FastAPI (backend), SQLite (database) |
| Version / Date | 0.1 draft / 2026-12-09 |
| Status | Draft for approval |

---

## 1. Purpose and Vision

Visage lets a user upload a photo, detects **every face** in it, and tells **who each person is**, similar to Facebook's photo tagging. People of interest (for example artists or football players) are recognized only if they have been **enrolled in the user's own gallery** with reference photos.

### 1.1 Glossary

| Term | Meaning |
|---|---|
| Person | A named identity in the gallery (name + category). |
| Reference photo | A photo of one Person's face used to enroll that Person. |
| Gallery | The set of all Persons and their reference photos / embeddings. |
| Embedding | A numeric vector that represents a face; used for comparison. |
| Analysis | One uploaded image plus all detected faces and their labels. |
| Face | One detected face inside an Analysis (bounding box, embedding, label). |
| Match score | Similarity (0–1) between a detected face and the best Person in the gallery. |
| Threshold | Minimum match score required to label a face with a Person; otherwise "Unknown". |

---

## 2. Functional Requirements (MVP)

Priority uses MoSCoW. All items below are **Must** unless noted.

### 2.1 Image analysis

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | The system shall let the user upload one image (JPEG or PNG) for analysis from the web UI. | Must |
| FR-002 | The system shall reject uploads that are not a decodable JPEG/PNG or that exceed the maximum size (default 10 MB), and shall show a clear error message. | Must |
| FR-003 | The system shall detect all human faces in the uploaded image (up to 50 faces per image). | Must |
| FR-004 | The system shall display the uploaded image with a bounding box drawn around each detected face. | Must |
| FR-005 | The system shall compare each detected face with the gallery and label it with the best-matching Person if the match score is at or above the threshold, otherwise label it "Unknown". | Must |
| FR-006 | The system shall show, for each face, its label (Person name or "Unknown") and match score, both on the image overlay and in a side list. | Must |
| FR-007 | The system shall show an explicit message when no face is detected, and a hint when the gallery is empty. | Must |

### 2.2 Gallery management

| ID | Requirement | Priority |
|---|---|---|
| FR-008 | The system shall let the user create a Person with a name and a category (Artist, Football player, Other). Names must be unique (case-insensitive). | Must |
| FR-009 | The system shall let the user add one or more reference photos to a Person. Each reference photo must contain exactly one detectable face; otherwise it is rejected with a reason. | Must |
| FR-010 | The system shall list Persons (thumbnail, name, category, number of reference photos) and show a Person's detail page with its reference photos. | Must |
| FR-011 | The system shall let the user edit a Person's name and category. | Should |
| FR-012 | The system shall let the user delete a single reference photo, and delete a Person together with all its reference photos and embeddings, after confirmation. | Must |

### 2.3 Tagging and correction

| ID | Requirement | Priority |
|---|---|---|
| FR-013 | The system shall let the user assign an "Unknown" face in an Analysis to an existing Person or to a newly created Person, with an option (default on) to also store that face as a reference photo. | Must |
| FR-014 | The system shall let the user correct a wrong label on a face by choosing another Person or marking it "Unknown". | Must |

### 2.4 History and settings

| ID | Requirement | Priority |
|---|---|---|
| FR-015 | The system shall save every successful Analysis (image, faces, labels, scores) and list past Analyses newest first. | Must |
| FR-016 | The system shall let the user reopen a past Analysis and see its boxes and labels. | Must |
| FR-017 | The system shall let the user delete an Analysis, removing its image file and face records. | Must |
| FR-018 | The system shall let the user change the match threshold (0.00–1.00) used for new Analyses. | Should |

---

## 3. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Performance | Analysis of an image up to 12 MP with up to 20 faces shall complete in ≤ 10 s on a laptop CPU (no GPU). The UI shall show a loading state. |
| NFR-002 | Accuracy (measured) | Accuracy shall be **measured and reported** on a self-built test set: detection recall, rank-1 identification accuracy, false-accept and false-reject rates at the chosen threshold. Initial targets: face-detection recall ≥ 90 % for faces ≥ 40 px; rank-1 accuracy ≥ 90 % for frontal, unoccluded faces. Targets are goals, not guarantees. |
| NFR-003 | Privacy | All processing shall run locally. No image or embedding shall be sent to a third-party service. |
| NFR-004 | Data deletion | Deleting a Person, reference photo or Analysis shall remove the related database rows, embeddings and files from disk. |
| NFR-005 | Ethics notice | The UI shall state that recognition only matches people enrolled in the user's gallery, that reference photos must be lawfully obtained, and that the app is for academic use. The app shall not include a built-in celebrity database or scrape the web for photos. |
| NFR-006 | Security | Uploads shall be validated by decoding, size-limited, guarded against oversized pixel dimensions, and stored under server-generated file names. CORS shall be limited to the frontend origin. The MVP has no authentication and is intended for localhost use only. |
| NFR-007 | Usability | Works in current desktop Chrome, Edge and Firefox at widths ≥ 1024 px. Bounding boxes shall stay aligned when the image is scaled. |
| NFR-008 | Portability | Runs on Windows, macOS and Linux with Python 3.11+ and Node 20+, CPU only. Setup shall be documented in ≤ 5 commands. |
| NFR-009 | Maintainability | The face engine shall sit behind an interface so the model can be replaced without changing API or UI. Automated tests shall cover the API and the recognition logic. |
| NFR-010 | Reliability | A failed Analysis or upload shall leave no orphan database rows or files. |
| NFR-011 | Reproducibility | Each Analysis shall record the model name and threshold used. |
| NFR-012 | Observability | The backend shall log each request with duration and, for analyses, inference time. |

---

## 4. User Stories and Acceptance Criteria

Format: **As a** user **I want** … **so that** …  — followed by Given/When/Then criteria.

### US-001 Upload an image  (FR-001, FR-002)
As a user, I want to upload a JPEG or PNG photo so that it can be analyzed.
- Given a valid 2 MB JPEG, when I upload it, then the analysis starts and a loading indicator is shown.
- Given a `.txt` file renamed to `.jpg`, when I upload it, then I see "Unsupported or corrupted image" and nothing is saved.
- Given an 11 MB image (limit 10 MB), when I upload it, then I see a size-limit message and nothing is saved.

### US-002 Detect multiple faces  (FR-003, FR-004)
As a user, I want all faces in the photo to be outlined so that I can see who was found.
- Given a photo with 5 clear faces, when the analysis finishes, then 5 boxes are drawn, one per face.
- Given I resize the browser window, then boxes remain aligned with the faces.

### US-003 Recognize enrolled people  (FR-005, FR-006)
As a user, I want each face labeled with a name and score so that I know who is who.
- Given Person "Alice" has ≥ 1 reference photo and a new photo of Alice, when analyzed, then her face is labeled "Alice" with a score ≥ threshold.
- Given a face of someone not in the gallery, then it is labeled "Unknown".
- Given any face, then the label and score appear both on the overlay and in the side list, and hovering a list item highlights its box.

### US-004 Clear feedback for empty cases  (FR-007)
As a user, I want clear messages when nothing can be found so that I am not confused.
- Given a landscape photo with no faces, then I see "No faces detected" and the Analysis is still saved.
- Given an empty gallery, then all faces are "Unknown" and a hint "Add people to your gallery" is shown.

### US-005 Create a person  (FR-008)
As a user, I want to add a person with a name and category so that they can be recognized.
- Given I enter "Lionel Messi" and category Football player, when I save, then he appears in the list.
- Given a Person named "lionel messi" already exists, when I save, then I see "Name already exists" and nothing is created.

### US-006 Add reference photos  (FR-009)
As a user, I want to add photos to a person so that recognition is more reliable.
- Given a photo with exactly one face, when I add it, then it appears in the person's reference list.
- Given a photo with 0 faces or 2+ faces, when I add it, then it is rejected with the reason and the others in the same batch are still processed.

### US-007 Browse and edit people  (FR-010, FR-011)
As a user, I want to browse and edit people so that I can maintain my gallery.
- Given 3 people exist, then the list shows each with thumbnail, name, category and photo count.
- Given I rename a person, then the new name shows in the list and in future analyses.

### US-008 Delete people and photos  (FR-012)
As a user, I want to delete a person or a photo so that I control my data.
- Given I click delete on a Person, when I confirm, then the Person, its photos, embeddings and files are removed; if I cancel, nothing changes.
- Given I delete one reference photo of a Person with three, then two remain and recognition uses only those two.

### US-009 Tag an unknown face  (FR-013)
As a user, I want to name an unknown face so that the app knows them next time.
- Given an "Unknown" face, when I choose "Assign" and pick or create a Person, then the face shows that Person's name.
- Given "Add as reference" is on, then the Person's reference count increases by 1 and a later photo of them is recognized.

### US-010 Correct a wrong label  (FR-014)
As a user, I want to fix a wrong label so that my history is accurate.
- Given a face labeled "Alice" that is actually "Bob", when I reassign it to Bob, then the label changes immediately and persists after reload.
- Given I choose "Mark as Unknown", then the face shows "Unknown".

### US-011 View history  (FR-015, FR-016)
As a user, I want to see past analyses so that I can revisit results.
- Given 3 saved analyses, then the history lists them newest first with thumbnail, date and face count.
- Given I open one, then its boxes and labels display exactly as saved.

### US-012 Delete an analysis  (FR-017)
As a user, I want to delete an analysis so that unwanted images are removed.
- Given I confirm deletion, then it disappears from history and its files are removed from disk.

### US-013 Tune the threshold  (FR-018)
As a user, I want to adjust the match threshold so that I can trade off false matches and misses.
- Given I set the threshold to 0.60, then new analyses use 0.60 and old ones remain unchanged.
- Given I enter 1.5, then I see a validation error and the value is not saved.

### Traceability

| Story | FRs |
|---|---|
| US-001 | FR-001, FR-002 |
| US-002 | FR-003, FR-004 |
| US-003 | FR-005, FR-006 |
| US-004 | FR-007 |
| US-005 | FR-008 |
| US-006 | FR-009 |
| US-007 | FR-010, FR-011 |
| US-008 | FR-012 |
| US-009 | FR-013 |
| US-010 | FR-014 |
| US-011 | FR-015, FR-016 |
| US-012 | FR-017 |
| US-013 | FR-018 |

---

## 5. Requirements Review

### 5.1 Assumptions

| ID | Assumption |
|---|---|
| A-01 | Single user, local machine, no login. |
| A-02 | Recognition is **closed-set**: only people enrolled in the gallery can be named. There is no built-in artist or football-player database. The user supplies reference photos. |
| A-03 | Reference photos are lawfully obtained and used for academic purposes; the app does not scrape images. |
| A-04 | A pretrained face model is used. No model training or fine-tuning in the MVP; the study contribution is integration and evaluation. |
| A-05 | CPU-only inference. |
| A-06 | Typical inputs are ordinary photos, mostly frontal or near-frontal, with faces ≥ 40 px wide. |
| A-07 | Small gallery (≤ 200 people, ≤ 2,000 reference photos), so in-memory brute-force comparison is fast enough. |
| A-08 | Football players are recognized by face only, not by jersey, number or context. |
| A-09 | One image per analysis; no bulk upload. |
| A-10 | UI language is English. |

### 5.2 Edge cases

| ID | Edge case | Proposed behavior |
|---|---|---|
| E-01 | No face in image | Save analysis with 0 faces; show message (FR-007). |
| E-02 | More than 50 faces | Keep the 50 largest/highest-confidence faces; show a notice that some were skipped. |
| E-03 | Very small, blurry, profile, masked or sunglasses faces | Detection may miss them or scores may be low; no special handling in MVP; documented as a limitation. |
| E-04 | Two faces in one image match the same Person | Greedy one-to-one assignment: the highest score keeps the label; the other falls back to its next-best Person or "Unknown". |
| E-05 | Duplicate Person name (case-insensitive) | Reject (HTTP 409). |
| E-06 | Reference photo with 0 or 2+ faces | Reject that file with a reason; continue with the rest of the batch. |
| E-07 | Same reference photo uploaded twice | Allowed in MVP (no de-duplication); noted as a limitation. |
| E-08 | Photo rotated via EXIF orientation | Apply EXIF rotation before detection so boxes match what the user sees. |
| E-09 | Grayscale, CMYK, RGBA or palette images | Convert to RGB before processing. |
| E-10 | Corrupted file, wrong extension, or huge pixel dimensions (decompression bomb) | Reject with a clear message; limit maximum pixel count. |
| E-11 | Person deleted but past analyses still reference them | Faces keep their record; the label reverts to "Unknown" in the UI. |
| E-12 | Threshold or gallery changes after an analysis | Past analyses are **not** recomputed in MVP. They show the threshold used at the time. |
| E-13 | Look-alikes, relatives, twins, aging, children | Possible false matches; documented as a limitation in the evaluation. |
| E-14 | Photo of a photo, poster or screen | No anti-spoofing; out of scope. |
| E-15 | Two uploads at the same time | Requests are handled safely; inference may serialize; no data corruption. |
| E-16 | Model not yet downloaded or loaded | Backend loads the model at startup; health endpoint reports "model not ready" until done. |
| E-17 | Disk full or file write failure | Roll back the database transaction, delete partial files, return a server error (NFR-010). |

### 5.3 Unclear behavior and proposed decisions

| ID | Question | Proposed default (needs your approval) |
|---|---|---|
| Q-01 | A Person has several reference photos; which score counts? | The **highest** similarity among that Person's references. |
| Q-02 | Minimum references per Person? | 1 is enough; the UI recommends 3–5 varied photos. |
| Q-03 | What does the threshold mean and what is its default? | Cosine similarity of face embeddings; provisional default **0.45**, to be tuned on the evaluation set. |
| Q-04 | Reference photo with several faces: reject or pick the largest? | Reject (safer, avoids enrolling the wrong person). |
| Q-05 | Does a label correction (FR-014) also add a reference photo? | Assigning to a Person offers "Add as reference" (default on); "Mark as Unknown" never adds one. |
| Q-06 | Are categories fixed or free text? | Fixed list in MVP: Artist, Football player, Other. |
| Q-07 | Maximum image size for processing? | Detection runs on a copy resized to ≤ 1600 px on the long side; boxes are stored in original-image pixels. |
| Q-08 | Show alternative candidates (top-3) for a face? | Not in MVP (listed under Later). |
| Q-09 | Is "like Facebook" auto-suggestion or auto-tagging of strangers? | Only people already in the gallery are suggested or named. Strangers stay "Unknown". |

---

## 6. MVP Scope

### 6.1 In scope
- Upload, detect, recognize, and display results (FR-001 to FR-007)
- Gallery CRUD with reference photos (FR-008 to FR-012)
- Tagging unknown faces and correcting labels (FR-013, FR-014)
- Analysis history (FR-015 to FR-017)
- Threshold setting (FR-018)
- Evaluation of accuracy on a small self-built test set (NFR-002)

### 6.2 Out of scope (not in MVP)
- Authentication, multiple users, cloud deployment
- Video or webcam input, batch upload
- Model training or fine-tuning
- Built-in celebrity datasets or web scraping of photos
- Re-analyzing old images after the gallery changes
- Top-k candidate suggestions, clustering of unknown faces
- Age, gender or emotion estimation
- Anti-spoofing / liveness detection
- Mobile layout, export to CSV, i18n

### 6.3 MVP Definition of Done
1. All **Must** FRs pass their acceptance criteria.
2. NFR-001, NFR-004, NFR-005 and NFR-010 are verified.
3. An evaluation report with the NFR-002 metrics exists.
4. README explains setup, the model download, and the ethics notice.
