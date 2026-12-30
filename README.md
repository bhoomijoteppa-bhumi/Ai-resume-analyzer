# AI Resume Analyzer Using AI

A complete, working full-stack web application built as a **Computer Science & Engineering mini project** using **HTML, CSS, JavaScript**, **Python Flask**, **PyPDF2 / PyMuPDF**, **spaCy**, **Scikit-learn**, and **SQLite**.

Every match score, skill match, missing skill list, and improvement suggestion is genuinely computed from the extracted text of the uploaded PDF resume — **no fake or hardcoded analysis results**.

---

## Website Pages

1. **Home Page (`/`)** — Project overview, live SQLite statistics, 4-step workflow, supported job role cards, and key features.
2. **Resume Analyzer Page (`/analyzer`)** — Drag-and-drop PDF upload, 5 job role selector (or Custom Job Description mode), 5 real downloadable sample PDFs, interactive results dashboard (animated matching percentage circle, breakdown bars, matched skills, missing skills, suggestions, categorized skills, top NLP keywords), and SQLite history table.
3. **About Project Page (`/about`)** — Problem statement, objective, system architecture diagram, technology stack, live active runtime engine status, transparent scoring formula, and academic team details.
4. **Contact Page (`/contact`)** — Working contact & feedback form stored directly in SQLite (`contact_messages` table), department details, and interactive FAQ accordion.

---

## Key Features

- **PDF Upload & Validation**: Accepts text-based `.pdf` files (up to 5 MB). Safely rejects wrong file types, empty files, corrupted PDFs, password-protected PDFs, and scanned image-only PDFs.
- **Text Extraction**: Uses **PyPDF2** and **PyMuPDF (`fitz`)** (automatic upgrade/fallback when available).
- **AI / NLP & Skill Detection**: Uses **spaCy** (with automatic fallback if unavailable) and boundary-safe regex matchers to detect **78 skills**, including:
  `Python`, `Java`, `C`, `C++`, `HTML`, `CSS`, `JavaScript`, `SQL`, `Machine Learning`, `Data Science`, and more.
- **5 Target Job Roles**:
  - Web Developer
  - Python Developer
  - Data Analyst
  - AI/ML Engineer
  - Software Developer
- **Custom Job Description Mode**: Paste any job posting to compute dynamic similarity and skill gaps.
- **Transparent Match Score (0–100%)**:
  - **50%** Required Role Skills Coverage
  - **25%** TF-IDF Cosine Similarity (**Scikit-learn**)
  - **15%** Preferred / Bonus Skills Coverage
  - **10%** Resume Structure & Quality (contact info, education, projects/experience, action verbs, quantified achievements)
- **Results Dashboard & Tools**: Animated SVG match progress circle, weighted breakdown bars, matched & missing skill clouds, prioritized suggestions, copy tips, export JSON, print to PDF.
- **SQLite Database**: Automatically initializes `data/resume_analyzer.db` (configurable via `DATABASE_PATH`) storing analysis history (`analyses`) and contact form messages (`contact_messages`).
- **Real Sample PDFs**: Auto-generates 5 downloadable sample PDF resumes inside `samples/` matching all 5 roles.
- **Production & Render Ready**: Configured with `gunicorn`, `0.0.0.0:$PORT`, debug mode disabled by default, `Procfile`, `render.yaml`, and `.gitignore`.

---

## Project Structure

```text
ai resume analyzer/
├── backend/
│   ├── app.py              # Flask server, 4 page routes, REST APIs, validation & error handling
│   ├── analyzer.py         # PyPDF2/PyMuPDF extraction, spaCy NLP & Scikit-learn TF-IDF scoring
│   ├── database.py         # SQLite persistence layer (analyses & contact_messages)
│   ├── job_roles.py        # 5 job roles, 75+ skill catalog & sample resume texts
│   └── generate_samples.py # Generates real sample PDFs into samples/
├── frontend/
│   ├── templates/
│   │   ├── base.html       # Shared layout, sticky navbar, mobile menu & footer
│   │   ├── home.html       # Home page
│   │   ├── analyzer.html   # Resume Analyzer page, dashboard & SQLite history
│   │   ├── about.html      # About Project page
│   │   ├── contact.html    # Contact page & FAQ
│   │   └── result.html     # Server-rendered fallback page (if JS is disabled / errors)
│   └── static/
│       ├── css/style.css   # White & light-blue responsive stylesheet
│       └── js/
│           ├── common.js   # Mobile navigation & toast helper
│           ├── analyzer.js # Drag-drop upload, API calls, progress circle & history
│           └── contact.js  # Contact form submission & FAQ accordion
├── data/                   # SQLite database (auto-created: resume_analyzer.db)
├── samples/                # 5 generated sample PDF resumes for instant testing
├── uploads/                # Temporary PDF upload folder (auto-cleaned after reading)
├── app.py                  # Production WSGI entry point (`app:app`) & root launcher
├── Procfile                # Gunicorn process command for PaaS hosts
├── render.yaml             # Render Blueprint configuration
├── .gitignore              # Excludes venvs, caches, private uploads, DB & secrets
├── requirements.txt        # Python dependencies (incl. gunicorn)
└── README.md               # Documentation, localhost & Render deployment guide
```

---

## How to Run on Localhost (Windows PowerShell)

### 1. Open a terminal in the project folder
```powershell
cd "c:\Users\bhoom\Downloads\ai resume analyzer"
```

### 2. Create and activate a virtual environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(If PowerShell blocks script activation, run commands with `.\.venv\Scripts\python.exe` directly.)*

### 3. Install dependencies
```powershell
python -m pip install -r requirements.txt
```

*(Optional for spaCy English NER model)*:
```powershell
python -m spacy download en_core_web_sm
```

### 4. Start the Flask server
```powershell
python app.py
```
*(or `python backend/app.py`)*

### 5. Open the website in your browser
- **Home**: [http://127.0.0.1:5000/](http://127.0.0.1:5000/)
- **Resume Analyzer**: [http://127.0.0.1:5000/analyzer](http://127.0.0.1:5000/analyzer)
- **About Project**: [http://127.0.0.1:5000/about](http://127.0.0.1:5000/about)
- **Contact**: [http://127.0.0.1:5000/contact](http://127.0.0.1:5000/contact)
- **Health Check API**: [http://127.0.0.1:5000/health](http://127.0.0.1:5000/health)

---

## How to Test Everything

1. Go to **Resume Analyzer** (`/analyzer`) and click **Analyze PDF** on any sample resume card (reads the actual `.pdf` file in `samples/` and saves the result to SQLite).
2. Download a sample PDF or upload your own PDF resume, select a role (e.g., **Software Developer**, **AI/ML Engineer**, **Data Analyst**), and click **Analyze Resume**.
3. Cross-role check: analyze `sample_web_developer.pdf` against **AI/ML Engineer** to verify a lower score and accurate missing skills (`Machine Learning`, `Data Science`, `Scikit-Learn`, etc.).
4. Test invalid file handling: try uploading a `.txt` file or submitting without selecting a PDF or job role.
5. Reload the page and click **View** in **Recent Analysis History** to confirm SQLite persistence, then test **Delete**.
6. Submit a message on **Contact** (`/contact`) to confirm SQLite stores the message and increments the stored message count.

---

## Deploying Publicly on Render

This project is pre-configured for **Render Web Service** deployment (`app:app` via Gunicorn).

### Exact Render Commands
- **Build Command**:
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```bash
  gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120
  ```
- **Health Check Path**: `/health`

### Step-by-Step Deployment Guide

1. **Push your project to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Prepare AI Resume Analyzer for Render deployment"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
   *(The included `.gitignore` automatically excludes `.venv/`, `__pycache__/`, uploaded resumes in `uploads/`, SQLite `.db` files, and `.env` secrets.)*

2. **Create a new Web Service on Render**:
   - Sign in at [https://dashboard.render.com](https://dashboard.render.com).
   - Click **New + → Web Service** and connect your GitHub repository.
   - *(Alternative: click **New + → Blueprint** to automatically load `render.yaml`.)*

3. **Configure Service Settings**:
   - **Runtime**: `Python`
   - **Root Directory**: *(leave blank — uses repository root)*
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
   - **Instance Type**: Free

4. **Set Environment Variables (recommended)**:
   - `FLASK_DEBUG` = `0` *(debug mode is already off by default)*
   - `SECRET_KEY` = *(click Generate in Render)*
   - `PYTHON_VERSION` = `3.12.9` *(optional — recommended for fast prebuilt wheels for `spaCy`, `scikit-learn`, and `PyMuPDF`)*
   - `DATABASE_PATH` = `/var/data/resume_analyzer.db` *(only if you attach a Render Persistent Disk mounted at `/var/data`)*
   - `UPLOAD_FOLDER` = `/tmp/uploads` *(optional — uploaded PDFs are always deleted immediately after text extraction)*

5. **Set Health Check Path** (under **Advanced**):
   - `/health`

6. **Click "Create Web Service"** and wait for the build & deploy to turn **Live**.

### Important Deployment Notes
- **SQLite on Render Free Tier**: Render's free tier uses an ephemeral filesystem, so `data/resume_analyzer.db` is recreated on restarts/redeploys. For permanent history across deploys, attach a **Render Disk** (e.g., `/var/data`) and set `DATABASE_PATH=/var/data/resume_analyzer.db`.
- **Single Gunicorn Worker + Threads (`--workers 1 --threads 4`)**: Keeps memory usage comfortably within Render's 512 MB free plan and prevents SQLite write lock contention.
- **Privacy**: Uploaded PDFs are processed temporarily and deleted immediately in a `finally` block after text extraction.
- **Optional spaCy English NER Model**: To enable full named-entity extraction on Render, you may change the Build Command to:
  ```bash
  pip install -r requirements.txt && python -m spacy download en_core_web_sm
  ```
  *(Without it, the app still runs cleanly using the built-in blank spaCy tokenizer / rule-based NLP fallback.)*
