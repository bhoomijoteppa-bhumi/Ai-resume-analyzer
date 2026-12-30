"""
Flask Backend Server — AI Resume Analyzer Using AI

Serves all 4 website pages from ../frontend/templates:
  - /          Home page
  - /analyzer  Resume Analyzer & interactive dashboard
  - /about     About Project page
  - /contact   Contact & feedback page

Also provides REST API endpoints for PDF upload, real text extraction
(PyPDF2 / PyMuPDF), AI/NLP skill matching (spaCy / Scikit-learn), SQLite
analysis history persistence, and contact form submissions.
"""

from __future__ import annotations

import os
import re
import secrets
import sys
import uuid
from typing import Any

# Ensure sibling modules in backend/ are importable regardless of working directory
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from analyzer import analyze_resume_text, extract_text_from_pdf, get_engine_status
from database import (
    delete_analysis,
    get_analysis_by_id,
    get_dashboard_stats,
    get_recent_analyses,
    init_db,
    save_analysis,
    save_contact_message,
)
from generate_samples import generate_all_sample_pdfs
from job_roles import JOB_ROLES, SAMPLE_RESUMES, SKILL_CATALOG

PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")
TEMPLATE_DIR = os.path.join(FRONTEND_DIR, "templates")
STATIC_DIR = os.path.join(FRONTEND_DIR, "static")
UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER") or os.path.join(PROJECT_ROOT, "uploads")
SAMPLES_FOLDER = os.path.join(PROJECT_ROOT, "samples")
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SAMPLES_FOLDER, exist_ok=True)

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
    static_url_path="/static",
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["DEBUG"] = False

# Initialize SQLite database and generate real sample PDFs on startup
init_db()
generate_all_sample_pdfs(SAMPLES_FOLDER)

# Remove obsolete sample PDF from earlier version if present
_OBSOLETE_SAMPLE = os.path.join(SAMPLES_FOLDER, "sample_java_developer.pdf")
if os.path.exists(_OBSOLETE_SAMPLE):
    try:
        os.remove(_OBSOLETE_SAMPLE)
    except OSError:
        pass


def _save_validate_and_extract_pdf(file_storage) -> tuple[str, dict[str, Any]]:
    """Save an uploaded PDF temporarily, validate it, extract text, and delete it."""
    if not file_storage or not file_storage.filename:
        raise ValueError("Please select a PDF resume file to upload.")

    original_name = file_storage.filename.strip()
    if not original_name.lower().endswith(".pdf"):
        raise ValueError("Invalid file format. Only PDF (.pdf) files are accepted.")

    safe_name = secure_filename(original_name) or "resume.pdf"
    temp_path = os.path.join(
        app.config["UPLOAD_FOLDER"], f"{uuid.uuid4().hex}_{safe_name}"
    )

    try:
        file_storage.save(temp_path)

        if os.path.getsize(temp_path) == 0:
            raise ValueError("The uploaded PDF file is empty (0 bytes).")

        with open(temp_path, "rb") as f:
            header = f.read(5)
        if header != b"%PDF-":
            raise ValueError("The uploaded file is not a valid PDF document.")

        pdf_info = extract_text_from_pdf(temp_path)
        return original_name, pdf_info
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


def _build_roles_payload() -> dict[str, dict[str, Any]]:
    return {
        name: {
            "title": info["title"],
            "category": info["category"],
            "summary": info["summary"],
            "required_skills": info["required_skills"],
            "preferred_skills": info["preferred_skills"],
        }
        for name, info in JOB_ROLES.items()
    }


def _build_samples_payload() -> list[dict[str, str]]:
    return [
        {
            "id": sample["id"],
            "label": sample["label"],
            "role": sample["role"],
            "description": sample["description"],
            "filename": sample["filename"],
        }
        for sample in SAMPLE_RESUMES.values()
    ]


# ==========================================================================
# Website Pages (4 Main Pages)
# ==========================================================================


@app.route("/")
def home():
    """Home page — overview, live SQLite stats, workflow, and job role cards."""
    stats = get_dashboard_stats()
    return render_template(
        "home.html",
        active_page="home",
        roles=_build_roles_payload(),
        stats=stats,
        skills_count=len(SKILL_CATALOG),
        engines=get_engine_status(),
    )


@app.route("/analyzer")
def analyzer_page():
    """Resume Analyzer page — upload PDF, select role, results dashboard & history."""
    selected_role = (request.args.get("role") or "").strip()
    if selected_role not in JOB_ROLES:
        selected_role = ""
    return render_template(
        "analyzer.html",
        active_page="analyzer",
        roles=_build_roles_payload(),
        samples=_build_samples_payload(),
        history=get_recent_analyses(limit=10),
        selected_role=selected_role,
        engines=get_engine_status(),
    )


@app.route("/about")
def about_page():
    """About Project page — architecture, tech stack, scoring formula & team info."""
    return render_template(
        "about.html",
        active_page="about",
        roles=_build_roles_payload(),
        skills_count=len(SKILL_CATALOG),
        stats=get_dashboard_stats(),
        engines=get_engine_status(),
    )


@app.route("/contact")
def contact_page():
    """Contact page — SQLite-backed inquiry/feedback form and FAQ."""
    return render_template(
        "contact.html",
        active_page="contact",
        stats=get_dashboard_stats(),
    )


# ==========================================================================
# REST API Endpoints
# ==========================================================================


@app.route("/api/roles", methods=["GET"])
def api_roles():
    """Return the 5 supported target job roles and their required/preferred skills."""
    return jsonify({"roles": _build_roles_payload()})


@app.route("/api/stats", methods=["GET"])
def api_stats():
    """Return aggregate statistics from SQLite."""
    stats = get_dashboard_stats()
    stats["roles_count"] = len(JOB_ROLES)
    stats["skills_count"] = len(SKILL_CATALOG)
    stats["engines"] = get_engine_status()
    return jsonify(stats)


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """Analyze an uploaded PDF resume against the selected role or custom JD."""
    file = request.files.get("resume")
    role = (request.form.get("role") or "").strip()
    custom_jd = (request.form.get("custom_jd") or "").strip()
    mode = (request.form.get("mode") or "preset").strip()

    if mode == "custom" and not custom_jd:
        return (
            jsonify({"error": "Please paste a custom Job Description to analyze against."}),
            400,
        )
    if mode != "custom" and not role:
        return jsonify({"error": "Please select a job role from the dropdown."}), 400

    try:
        original_name, pdf_info = _save_validate_and_extract_pdf(file)
        result = analyze_resume_text(
            pdf_info["text"],
            role_name=role if mode != "custom" else None,
            custom_jd=custom_jd if mode == "custom" else None,
            source_meta={
                "filename": original_name,
                "page_count": pdf_info["page_count"],
                "source_type": f"PDF Upload ({pdf_info['extractor']})",
                "extractor": pdf_info["extractor"],
            },
        )
        analysis_id = save_analysis(result)
        result["analysis_id"] = analysis_id
        return jsonify({"status": "success", "analysis": result})
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception:
        return (
            jsonify(
                {
                    "error": (
                        "An unexpected error occurred while analyzing the PDF. "
                        "Please verify the file is a valid text-based PDF and try again."
                    )
                }
            ),
            500,
        )


@app.route("/api/test-sample/<sample_id>", methods=["POST"])
def api_test_sample(sample_id: str):
    """
    Analyze one of the real generated PDF files stored in samples/ by running
    the exact same PDF extraction + NLP/TF-IDF pipeline and saving to SQLite.
    """
    sample = SAMPLE_RESUMES.get(sample_id)
    if not sample:
        return jsonify({"error": "Requested sample PDF was not found."}), 404

    pdf_path = os.path.join(SAMPLES_FOLDER, sample["filename"])
    if not os.path.exists(pdf_path):
        generate_all_sample_pdfs(SAMPLES_FOLDER)

    payload = request.get_json(silent=True) or {}
    requested_role = (payload.get("role") or sample["role"]).strip()
    custom_jd = (payload.get("custom_jd") or "").strip()

    try:
        pdf_info = extract_text_from_pdf(pdf_path)
        result = analyze_resume_text(
            pdf_info["text"],
            role_name=requested_role if not custom_jd else None,
            custom_jd=custom_jd or None,
            source_meta={
                "filename": sample["filename"],
                "page_count": pdf_info["page_count"],
                "source_type": f"Sample PDF ({pdf_info['extractor']})",
                "extractor": pdf_info["extractor"],
            },
        )
        analysis_id = save_analysis(result)
        result["analysis_id"] = analysis_id
        return jsonify({"status": "success", "analysis": result})
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception:
        return jsonify({"error": "Unable to analyze the sample PDF file."}), 500


@app.route("/api/sample-pdf/<sample_id>", methods=["GET"])
def download_sample_pdf(sample_id: str):
    """Download a sample PDF resume for manual upload testing."""
    sample = SAMPLE_RESUMES.get(sample_id)
    if not sample:
        return jsonify({"error": "Sample PDF not found."}), 404

    pdf_path = os.path.join(SAMPLES_FOLDER, sample["filename"])
    if not os.path.exists(pdf_path):
        generate_all_sample_pdfs(SAMPLES_FOLDER)

    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=sample["filename"],
    )


@app.route("/api/history", methods=["GET"])
def api_history():
    """Return recent saved resume analyses from SQLite."""
    limit = min(max(request.args.get("limit", default=12, type=int), 1), 50)
    return jsonify({"history": get_recent_analyses(limit=limit)})


@app.route("/api/history/<int:analysis_id>", methods=["GET"])
def api_history_detail(analysis_id: int):
    """Return a full saved analysis report from SQLite by ID."""
    report = get_analysis_by_id(analysis_id)
    if not report:
        return jsonify({"error": "Analysis record not found."}), 404
    return jsonify({"status": "success", "analysis": report})


@app.route("/api/history/<int:analysis_id>", methods=["DELETE"])
def api_history_delete(analysis_id: int):
    """Delete a saved analysis record from SQLite."""
    deleted = delete_analysis(analysis_id)
    if not deleted:
        return jsonify({"error": "Analysis record not found."}), 404
    return jsonify({"status": "success", "deleted_id": analysis_id})


@app.route("/api/contact", methods=["POST"])
def api_contact():
    """Validate and save a contact message into SQLite."""
    payload = request.get_json(silent=True) or request.form
    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip()
    subject = (payload.get("subject") or "General Inquiry").strip()
    message = (payload.get("message") or "").strip()

    if len(name) < 2:
        return jsonify({"error": "Please enter your full name (at least 2 characters)."}), 400
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(subject) < 3:
        return jsonify({"error": "Please enter a short subject line."}), 400
    if len(message) < 10:
        return jsonify({"error": "Please enter a message of at least 10 characters."}), 400

    msg_id = save_contact_message(
        name=name[:120],
        email=email[:160],
        subject=subject[:160],
        message=message[:3000],
    )
    return (
        jsonify(
            {
                "status": "success",
                "message_id": msg_id,
                "message": "Thank you! Your message has been received and saved successfully.",
            }
        ),
        201,
    )


@app.route("/analyze", methods=["POST"])
def analyze_form_fallback():
    """Server-rendered fallback route if the form is submitted without JavaScript."""
    file = request.files.get("resume")
    role = (request.form.get("role") or "").strip()
    custom_jd = (request.form.get("custom_jd") or "").strip()
    mode = (request.form.get("mode") or "preset").strip()

    try:
        if mode == "custom" and not custom_jd:
            raise ValueError("Please paste a custom Job Description.")
        if mode != "custom" and not role:
            raise ValueError("Please select a target job role.")

        original_name, pdf_info = _save_validate_and_extract_pdf(file)
        result = analyze_resume_text(
            pdf_info["text"],
            role_name=role if mode != "custom" else None,
            custom_jd=custom_jd if mode == "custom" else None,
            source_meta={
                "filename": original_name,
                "page_count": pdf_info["page_count"],
                "source_type": f"PDF Upload ({pdf_info['extractor']})",
                "extractor": pdf_info["extractor"],
            },
        )
        result["analysis_id"] = save_analysis(result)
        return render_template(
            "result.html", active_page="analyzer", analysis=result, error=None
        )
    except ValueError as err:
        return (
            render_template(
                "result.html", active_page="analyzer", analysis=None, error=str(err)
            ),
            400,
        )


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint verifying Flask, SQLite, roles, and active engines."""
    stats = get_dashboard_stats()
    return jsonify(
        {
            "status": "ok",
            "app": "AI Resume Analyzer Using AI",
            "roles": list(JOB_ROLES.keys()),
            "skills_tracked": len(SKILL_CATALOG),
            "samples_count": len(SAMPLE_RESUMES),
            "database": "SQLite",
            "stored_analyses": stats["total_analyses"],
            "engines": get_engine_status(),
        }
    )


@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(_err):
    message = "File is too large. Maximum allowed PDF size is 5 MB."
    if request.path.startswith("/api/"):
        return jsonify({"error": message}), 413
    return (
        render_template(
            "result.html", active_page="analyzer", analysis=None, error=message
        ),
        413,
    )


@app.errorhandler(404)
def handle_not_found(_err):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found."}), 404
    return (
        render_template(
            "result.html",
            active_page="",
            analysis=None,
            error="The page you requested was not found (404).",
        ),
        404,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    app.run(host="0.0.0.0", port=port, debug=debug)
