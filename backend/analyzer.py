"""
AI / NLP & Machine Learning Resume Analysis Engine
for AI Resume Analyzer Using AI.

Technologies integrated:
1. PDF Extraction : PyMuPDF (fitz) when available, with PyPDF2 as reliable primary/fallback.
2. NLP Pipeline   : spaCy (en_core_web_sm when installed, else spacy.blank("en")),
                    with a transparent pure-Python NLP fallback if OS Application
                    Control blocks compiled DLLs.
3. ML Similarity  : Scikit-learn (TfidfVectorizer + cosine_similarity), with a
                    mathematically equivalent pure-Python TF-IDF fallback ONLY if
                    OS Application Control blocks compiled sklearn DLLs.

Every score is genuinely calculated from the extracted PDF text and target role.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from PyPDF2 import PdfReader

from job_roles import ACTION_VERBS, JOB_ROLES, SKILL_CATALOG

# --- Optional PyMuPDF (pymupdf) ---
try:
    import pymupdf as fitz  # type: ignore

    PYMUPDF_AVAILABLE = True
    PYMUPDF_ERROR: str | None = None
except Exception as _fitz_err:
    fitz = None
    PYMUPDF_AVAILABLE = False
    PYMUPDF_ERROR = str(_fitz_err)

# --- Optional spaCy ---
_SPACY_NLP = None
SPACY_AVAILABLE = False
SPACY_ENGINE_NAME = "Rule-based NLP (Python regex tokenizer)"
SPACY_ERROR: str | None = None

try:
    import spacy  # type: ignore

    try:
        _SPACY_NLP = spacy.load("en_core_web_sm")
        SPACY_ENGINE_NAME = "spaCy (en_core_web_sm)"
    except Exception:
        _SPACY_NLP = spacy.blank("en")
        SPACY_ENGINE_NAME = "spaCy (blank en tokenizer)"
    SPACY_AVAILABLE = True
except Exception as _spacy_err:
    SPACY_AVAILABLE = False
    SPACY_ERROR = str(_spacy_err)

# --- Scikit-learn TF-IDF ---
try:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    SKLEARN_AVAILABLE = True
    SKLEARN_ENGINE_NAME = "Scikit-learn TF-IDF + Cosine Similarity"
    SKLEARN_IMPORT_ERROR: str | None = None
except Exception as _sklearn_err:
    ENGLISH_STOP_WORDS = frozenset(
        {
            "a", "about", "above", "across", "after", "again", "against", "all", "almost",
            "alone", "along", "already", "also", "although", "always", "am", "among", "an",
            "and", "another", "any", "are", "around", "as", "at", "back", "be", "because",
            "been", "before", "being", "below", "between", "both", "but", "by", "can",
            "could", "did", "do", "does", "done", "down", "during", "each", "either",
            "else", "enough", "even", "ever", "every", "few", "for", "from", "further",
            "get", "give", "go", "had", "has", "have", "having", "he", "her", "here",
            "him", "his", "how", "if", "in", "into", "is", "it", "its", "just", "keep",
            "know", "last", "least", "less", "let", "like", "made", "make", "many", "may",
            "me", "might", "more", "most", "mostly", "much", "must", "my", "need", "never",
            "new", "next", "no", "not", "now", "of", "off", "often", "on", "once", "one",
            "only", "onto", "or", "other", "our", "out", "over", "own", "part", "per",
            "put", "rather", "same", "see", "seem", "several", "she", "should", "show",
            "since", "so", "some", "someone", "something", "still", "such", "take", "than",
            "that", "the", "their", "them", "then", "there", "these", "they", "this",
            "those", "though", "through", "to", "together", "too", "toward", "under",
            "until", "up", "upon", "us", "use", "used", "very", "was", "way", "we", "well",
            "were", "what", "when", "where", "which", "while", "who", "whom", "whose",
            "why", "will", "with", "within", "without", "would", "yet", "you", "your",
        }
    )
    TfidfVectorizer = None
    cosine_similarity = None
    SKLEARN_AVAILABLE = False
    SKLEARN_ENGINE_NAME = "Pure-Python TF-IDF Cosine Similarity (sklearn DLL fallback)"
    SKLEARN_IMPORT_ERROR = str(_sklearn_err)

CUSTOM_STOPWORDS = frozenset(
    set(ENGLISH_STOP_WORDS)
    | {
        "resume", "curriculum", "vitae", "cv", "using", "used", "etc", "via",
        "looking", "seeking", "candidate", "experience", "role", "position",
        "skills", "skill", "summary", "objective", "profile", "projects",
        "project", "education", "work", "india", "example", "com",
    }
)


def get_engine_status() -> dict[str, Any]:
    """Report which real PDF/NLP/ML libraries are active in this environment."""
    return {
        "pdf_extractor": "PyMuPDF + PyPDF2" if PYMUPDF_AVAILABLE else "PyPDF2",
        "pymupdf_available": PYMUPDF_AVAILABLE,
        "spacy_available": SPACY_AVAILABLE,
        "nlp_engine": SPACY_ENGINE_NAME,
        "sklearn_available": SKLEARN_AVAILABLE,
        "similarity_engine": SKLEARN_ENGINE_NAME,
    }


def _clean_extracted_text(raw_text: str) -> str:
    cleaned_lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    return "\n".join(line for line in cleaned_lines if line)


def extract_text_from_pdf(file_path: str) -> dict[str, Any]:
    """
    Extract selectable text and page count from a PDF file.
    Uses PyPDF2 first (pure Python, reliable everywhere) and tries PyMuPDF if
    available and PyPDF2 returns very little text.
    """
    pypdf_error: Exception | None = None
    cleaned_text = ""
    page_count = 0
    extractor_used = "PyPDF2"

    try:
        reader = PdfReader(file_path)
        if reader.is_encrypted:
            decrypt_result = reader.decrypt("")
            if decrypt_result == 0:
                raise ValueError(
                    "This PDF is password-protected. Please upload an unlocked PDF resume."
                )

        page_count = len(reader.pages)
        if page_count == 0:
            raise ValueError("The uploaded PDF contains no pages.")

        pages_text: list[str] = []
        for page in reader.pages:
            try:
                extracted = page.extract_text() or ""
            except Exception:
                extracted = ""
            if extracted.strip():
                pages_text.append(extracted)

        cleaned_text = _clean_extracted_text("\n".join(pages_text))
    except ValueError:
        raise
    except Exception as exc:
        pypdf_error = exc

    # Fallback/upgrade to PyMuPDF when available and PyPDF2 failed or extracted sparse text
    if PYMUPDF_AVAILABLE and (pypdf_error is not None or len(cleaned_text.strip()) < 40):
        try:
            doc = fitz.open(file_path)
            if doc.is_encrypted:
                if not doc.authenticate(""):
                    doc.close()
                    raise ValueError(
                        "This PDF is password-protected. Please upload an unlocked PDF resume."
                    )
            page_count = len(doc)
            if page_count == 0:
                doc.close()
                raise ValueError("The uploaded PDF contains no pages.")
            mu_pages = [page.get_text("text") or "" for page in doc]
            doc.close()
            mu_text = _clean_extracted_text("\n".join(mu_pages))
            if len(mu_text.strip()) > len(cleaned_text.strip()):
                cleaned_text = mu_text
                extractor_used = "PyMuPDF (fitz)"
                pypdf_error = None
        except ValueError:
            raise
        except Exception:
            pass

    if pypdf_error is not None:
        raise ValueError(
            "Unable to read this file as a valid PDF. Please verify the file is not corrupted."
        ) from pypdf_error

    if len(cleaned_text.strip()) < 40:
        raise ValueError(
            "No selectable text could be extracted from this PDF. "
            "It appears to be a scanned or image-only PDF. Please export your resume as a text-based PDF."
        )

    return {
        "text": cleaned_text,
        "page_count": page_count,
        "extractor": extractor_used,
    }


def preprocess_text_for_nlp(text: str) -> str:
    """
    Normalize text for NLP & TF-IDF vectorization while preserving tech tokens
    like C++, C#, Node.js, CI/CD, and HTML5. Uses spaCy when available.
    """
    if _SPACY_NLP is not None:
        doc = _SPACY_NLP(text.lower()[:100000])
        tokens: list[str] = []
        for tok in doc:
            raw = tok.lemma_.strip() if tok.lemma_ and tok.lemma_ != "-PRON-" else tok.text.strip()
            cleaned = raw.strip(".,;:!?()[]{}'\"|")
            if len(cleaned) < 2 or cleaned in CUSTOM_STOPWORDS:
                continue
            if re.search(r"[a-z0-9]", cleaned):
                tokens.append(cleaned)
        if tokens:
            return " ".join(tokens)

    lowered = text.lower()
    cleaned_text = re.sub(r"[^a-z0-9+#./\-\s]", " ", lowered)
    raw_tokens = re.findall(r"[a-z0-9][a-z0-9+#./\-]*", cleaned_text)
    filtered = [
        tok.strip("./-")
        for tok in raw_tokens
        if len(tok.strip("./-")) >= 2 and tok.strip("./-") not in CUSTOM_STOPWORDS
    ]
    return " ".join(tok for tok in filtered if tok)


def extract_named_entities(text: str) -> dict[str, list[str]]:
    """Extract organizations/locations/people via spaCy NER when model supports it."""
    if _SPACY_NLP is None or "ner" not in getattr(_SPACY_NLP, "pipe_names", ()):
        return {}
    doc = _SPACY_NLP(text[:25000])
    grouped: dict[str, list[str]] = {}
    for ent in doc.ents:
        if ent.label_ not in {"ORG", "GPE", "PERSON"}:
            continue
        cleaned = re.sub(r"\s+", " ", ent.text).strip(" ,;:-")
        if 2 <= len(cleaned) <= 45:
            items = grouped.setdefault(ent.label_, [])
            if cleaned not in items and len(items) < 6:
                items.append(cleaned)
    return grouped


def _compile_alias_pattern(alias: str) -> re.Pattern[str]:
    """Create a boundary-safe regex pattern for aliases like C++, C#, Node.js, or SQL."""
    escaped = re.escape(alias.lower())
    return re.compile(rf"(?<![a-z0-9_+#.]){escaped}(?![a-z0-9_+#.])", re.IGNORECASE)


# Context-safe pattern for standalone programming language "C"
# Matches "Languages: C, C++", "C/C++", "C and Java", "Proficient in C," etc.
# Does NOT match random letter "c" in words, grades, or single-letter initials.
_STANDALONE_C_PATTERNS = [
    re.compile(r"(?<![a-z0-9_+#.])C\s*/\s*C\+\+", re.IGNORECASE),
    re.compile(r"(?<![a-z0-9_+#.])C\s*,\s*C\+\+", re.IGNORECASE),
    re.compile(r"(?<![a-z0-9_+#.])C\+\+\s*(?:,|/|and)\s*C(?![a-z0-9_+#.])", re.IGNORECASE),
    re.compile(r"(?:languages?|skills?|proficient in|experience in|using|knowledge of)\s*[:\-]?\s*(?:[A-Za-z0-9+#.\s,/()]{0,60}?)(?<![A-Za-z0-9_+#.])C(?=\s*(?:,|/|\||;|\band\b|\n|$|\())"),
    re.compile(r"(?<![A-Za-z0-9_+#.])C\s*,\s*(?:Java|Python|SQL|JavaScript|HTML|CSS|PHP|Go|Rust)\b"),
    re.compile(r"\b(?:Java|Python|SQL|JavaScript)\s*,\s*C(?=\s*(?:,|/|\||;|\band\b|\n|$))"),
]

_COMPILED_SKILLS: dict[str, tuple[str, list[re.Pattern[str]], bool]] = {
    skill: (
        meta["category"],
        [_compile_alias_pattern(alias) for alias in meta["aliases"]],
        bool(meta.get("standalone_c", False)),
    )
    for skill, meta in SKILL_CATALOG.items()
}


def extract_skills(text: str) -> dict[str, Any]:
    """Detect technical and domain skills grouped by category."""
    detected_skills: list[str] = []
    by_category: dict[str, list[str]] = {}

    for skill, (category, patterns, check_standalone_c) in _COMPILED_SKILLS.items():
        matched = any(pattern.search(text) for pattern in patterns)
        if not matched and check_standalone_c:
            matched = any(pattern.search(text) for pattern in _STANDALONE_C_PATTERNS)
        if matched:
            detected_skills.append(skill)
            by_category.setdefault(category, []).append(skill)

    return {
        "skills": detected_skills,
        "by_category": by_category,
    }


def extract_contact_and_links(text: str) -> dict[str, Any]:
    """Detect email, phone number, GitHub, and LinkedIn links."""
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4}", text
    )
    github_match = re.search(
        r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_.-]+", text, re.IGNORECASE
    )
    linkedin_match = re.search(
        r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+", text, re.IGNORECASE
    )

    return {
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "github": github_match.group(0) if github_match else None,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
        "has_email": bool(email_match),
        "has_phone": bool(phone_match),
        "has_github": bool(github_match),
        "has_linkedin": bool(linkedin_match),
    }


def _split_sections(text: str) -> dict[str, list[str]]:
    """Split resume text into common logical sections by heading."""
    section_headers = {
        "summary": {"summary", "profile", "objective", "about", "about me", "career objective"},
        "skills": {
            "skills", "technical skills", "core competencies", "technologies", "tech stack",
        },
        "education": {"education", "academic background", "qualifications", "academics"},
        "experience": {
            "experience", "work experience", "internship", "internships",
            "internship experience", "employment", "professional experience",
        },
        "projects": {"projects", "academic projects", "personal projects", "key projects"},
        "certifications": {"certifications", "certificates", "awards", "achievements", "courses"},
    }

    sections: dict[str, list[str]] = {"general": []}
    current_section = "general"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        normalized = re.sub(r"[:\-_|]+$", "", line).strip().lower()
        matched_section = None
        if len(normalized) <= 36:
            for sec_name, aliases in section_headers.items():
                if normalized in aliases:
                    matched_section = sec_name
                    break

        if matched_section:
            current_section = matched_section
            sections.setdefault(current_section, [])
        else:
            sections.setdefault(current_section, []).append(line)

    return sections


def extract_education(text: str, sections: dict[str, list[str]]) -> dict[str, Any]:
    """Extract degree, institution, year, and grade information."""
    degree_pattern = re.compile(
        r"\b(b\.?\s?tech|m\.?\s?tech|b\.?\s?e\.?|m\.?\s?e\.?|b\.?\s?sc|m\.?\s?sc|"
        r"bca|mca|bba|mba|ph\.?d|bachelor(?:'s)?|master(?:'s)?|diploma|"
        r"higher secondary|senior secondary|hsc|ssc|12th|10th)\b",
        re.IGNORECASE,
    )
    institution_pattern = re.compile(
        r"\b(university|institute|college|school|academy|polytechnic|iit|nit|vtu)\b",
        re.IGNORECASE,
    )
    gpa_pattern = re.compile(
        r"(?:cgpa|gpa|percentage|score)?\s*:?\s*(\d{1,2}\.\d{1,2}\s*(?:/\s*(?:10|4(?:\.0)?))?|\d{2,3}(?:\.\d+)?\s*%)",
        re.IGNORECASE,
    )
    year_pattern = re.compile(r"\b(19\d{2}|20\d{2})\b")

    edu_lines = sections.get("education", [])
    candidate_lines = edu_lines if edu_lines else text.splitlines()

    entries: list[dict[str, str]] = []
    seen_titles: set[str] = set()

    for idx, line in enumerate(candidate_lines):
        has_degree = bool(degree_pattern.search(line))
        has_inst = bool(institution_pattern.search(line))
        if not (has_degree or (edu_lines and has_inst)):
            continue

        combined = line
        if idx + 1 < len(candidate_lines) and not degree_pattern.search(candidate_lines[idx + 1]):
            next_line = candidate_lines[idx + 1]
            if (
                institution_pattern.search(next_line)
                or year_pattern.search(next_line)
                or gpa_pattern.search(next_line)
            ):
                combined = f"{line} — {next_line}"

        clean_key = combined[:80].lower()
        if clean_key in seen_titles:
            continue
        seen_titles.add(clean_key)

        years = year_pattern.findall(combined)
        year_label = (
            f"{years[0]} - {years[-1]}"
            if len(years) >= 2
            else (years[0] if years else "Year not specified")
        )
        gpa_match = gpa_pattern.search(combined)
        grade_label = gpa_match.group(0).strip(" :") if gpa_match else "Not listed"

        entries.append(
            {
                "title": combined,
                "period": year_label,
                "grade": grade_label,
            }
        )

    return {
        "detected": len(entries) > 0 or bool(edu_lines),
        "entries": entries[:4],
        "summary": (
            f"Identified {len(entries)} educational qualification(s)."
            if entries
            else (
                "Education section found — add clear degree and graduation year details."
                if edu_lines
                else "No formal education section clearly detected."
            )
        ),
    }


def extract_experience(text: str, sections: dict[str, list[str]]) -> dict[str, Any]:
    """Identify work experience, internships, projects, certifications, and level."""
    role_keywords = re.compile(
        r"\b(intern|internship|developer|engineer|analyst|trainee|associate|"
        r"consultant|architect|designer|specialist|lead|manager|freelance)\b",
        re.IGNORECASE,
    )
    date_range_pattern = re.compile(
        r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+)?(20\d{2}|19\d{2})\s*"
        r"(?:-|–|to)\s*"
        r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+)?(20\d{2}|19\d{2}|present|current)",
        re.IGNORECASE,
    )
    explicit_years = re.findall(
        r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?experience",
        text,
        re.IGNORECASE,
    )

    exp_lines = sections.get("experience", [])
    experience_entries: list[str] = []
    for line in exp_lines:
        clean = line.lstrip("•-* ").strip()
        if not clean:
            continue
        if (
            role_keywords.search(clean)
            or date_range_pattern.search(clean)
            or not line.startswith(("-", "•", "*"))
        ):
            if len(clean) >= 12 and clean not in experience_entries:
                experience_entries.append(clean)

    if not experience_entries:
        for line in text.splitlines():
            clean = line.lstrip("•-* ").strip()
            if (
                role_keywords.search(clean)
                and date_range_pattern.search(clean)
                and len(clean) >= 14
            ):
                if clean not in experience_entries:
                    experience_entries.append(clean)

    estimated_years = 0.0
    if explicit_years:
        estimated_years = max(float(y) for y in explicit_years)
    else:
        for start_y, end_y in date_range_pattern.findall(
            " ".join(exp_lines) if exp_lines else text
        ):
            start_int = int(start_y)
            end_int = 2026 if end_y.lower() in {"present", "current"} else int(end_y)
            if 0 <= end_int - start_int <= 25:
                estimated_years += max(0.3, float(end_int - start_int))

    if estimated_years >= 3:
        level = f"Experienced (~{round(estimated_years, 1)} yrs)"
    elif estimated_years >= 0.5 or experience_entries:
        level = "Internship / Early Career"
    else:
        level = "Fresher / Academic Profile"

    project_lines = sections.get("projects", [])
    projects: list[str] = []
    for line in project_lines:
        clean = line.lstrip("•-* ").strip()
        if not clean:
            continue
        is_header = bool(re.match(r"^\d+[\.)]\s+", clean)) or not line.startswith(("-", "•", "*"))
        if is_header and len(clean) >= 8:
            projects.append(clean)

    cert_lines = [
        line.lstrip("•-* ").strip()
        for line in sections.get("certifications", [])
        if len(line.strip()) > 6
    ]

    return {
        "detected": bool(experience_entries or exp_lines),
        "level": level,
        "estimated_years": round(estimated_years, 1),
        "entries": experience_entries[:5],
        "projects": projects[:5],
        "certifications": cert_lines[:5],
        "has_projects": bool(projects or project_lines),
        "has_certifications": bool(cert_lines),
    }


def _compute_pure_python_tfidf(clean_resume: str, clean_target: str) -> dict[str, Any]:
    """
    Mathematically equivalent TF-IDF (unigrams + bigrams, sublinear TF, smooth IDF,
    L2-normalized cosine similarity) used automatically when scikit-learn DLLs are
    blocked by an OS Application Control policy.
    """

    def ngrams(txt: str) -> list[str]:
        tokens = re.findall(r"[a-z0-9][a-z0-9+#./\-]*", txt)
        bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
        return tokens + bigrams

    docs = [ngrams(clean_resume), ngrams(clean_target)]
    if not docs[0] or not docs[1]:
        return {
            "cosine_similarity": 0.0,
            "top_keywords": [],
            "engine": SKLEARN_ENGINE_NAME,
        }

    vocab = set(docs[0]) | set(docs[1])
    doc_sets = [set(docs[0]), set(docs[1])]
    n_docs = len(docs)
    idf = {
        term: math.log((1 + n_docs) / (1 + sum(1 for ds in doc_sets if term in ds))) + 1.0
        for term in vocab
    }

    def vectorize(doc_tokens: list[str]) -> dict[str, float]:
        counts = Counter(doc_tokens)
        vec = {term: (1.0 + math.log(freq)) * idf[term] for term, freq in counts.items()}
        norm = math.sqrt(sum(val * val for val in vec.values())) or 1.0
        return {term: val / norm for term, val in vec.items()}

    res_vec = vectorize(docs[0])
    tgt_vec = vectorize(docs[1])

    common_terms = set(res_vec.keys()) & set(tgt_vec.keys())
    raw_sim = sum(res_vec[t] * tgt_vec[t] for t in common_terms)

    contributions = sorted(
        ((t, res_vec[t] * tgt_vec[t]) for t in common_terms),
        key=lambda item: item[1],
        reverse=True,
    )
    top_keywords = [term for term, _ in contributions[:14]]

    return {
        "cosine_similarity": float(raw_sim),
        "top_keywords": top_keywords,
        "engine": SKLEARN_ENGINE_NAME,
    }


def compute_tfidf_similarity(resume_text: str, target_text: str) -> dict[str, Any]:
    """Compute TF-IDF cosine similarity and top overlapping terms."""
    clean_resume = preprocess_text_for_nlp(resume_text)
    clean_target = preprocess_text_for_nlp(target_text)

    if not clean_resume or not clean_target:
        return {
            "cosine_similarity": 0.0,
            "top_keywords": [],
            "engine": SKLEARN_ENGINE_NAME,
        }

    if not SKLEARN_AVAILABLE:
        return _compute_pure_python_tfidf(clean_resume, clean_target)

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        token_pattern=r"(?u)\b[a-zA-Z0-9][a-zA-Z0-9+#./\-]*\b",
    )
    try:
        tfidf_matrix = vectorizer.fit_transform([clean_resume, clean_target])
    except ValueError:
        return {
            "cosine_similarity": 0.0,
            "top_keywords": [],
            "engine": SKLEARN_ENGINE_NAME,
        }

    raw_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    feature_names = vectorizer.get_feature_names_out()
    res_vec = tfidf_matrix[0].toarray().ravel()
    tgt_vec = tfidf_matrix[1].toarray().ravel()

    overlap = res_vec * tgt_vec
    top_indices = overlap.argsort()[::-1]
    top_keywords: list[str] = []
    for idx in top_indices:
        if overlap[idx] <= 0:
            break
        term = str(feature_names[idx])
        if term not in top_keywords:
            top_keywords.append(term)
        if len(top_keywords) >= 14:
            break

    return {
        "cosine_similarity": raw_sim,
        "top_keywords": top_keywords,
        "engine": SKLEARN_ENGINE_NAME,
    }


def _evaluate_resume_quality(
    text: str,
    contact: dict[str, Any],
    education: dict[str, Any],
    experience: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate ATS-readiness, writing quality, and quantified impact."""
    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)

    lower_text = text.lower()
    action_verbs_found = sorted(
        {verb for verb in ACTION_VERBS if re.search(rf"\b{verb}\b", lower_text)}
    )
    quantified_metrics = re.findall(
        r"\b\d+(?:\.\d+)?\s*(?:%|\+|x|k|hrs?|hours?|days?|users?|students?|records?|requests?|ms)\b",
        text,
        re.IGNORECASE,
    )

    score = 0.0
    if contact["has_email"]:
        score += 18
    if contact["has_phone"]:
        score += 12
    if contact["has_github"] or contact["has_linkedin"]:
        score += 12
    if education["detected"]:
        score += 18
    if experience["detected"] or experience["has_projects"]:
        score += 18
    if 180 <= word_count <= 950:
        score += 10
    elif word_count >= 100:
        score += 5
    if len(action_verbs_found) >= 3:
        score += 7
    elif action_verbs_found:
        score += 3.5
    if quantified_metrics:
        score += 5

    return {
        "score": round(min(score, 100.0), 1),
        "word_count": word_count,
        "action_verbs_found": action_verbs_found,
        "quantified_metrics_count": len(quantified_metrics),
        "quantified_examples": quantified_metrics[:6],
    }


def _build_suggestions(
    role_title: str,
    missing_required: list[str],
    missing_preferred: list[str],
    contact: dict[str, Any],
    education: dict[str, Any],
    experience: dict[str, Any],
    quality: dict[str, Any],
    semantic_pct: float,
) -> list[dict[str, str]]:
    """Generate prioritized, actionable improvement suggestions based on real gaps."""
    suggestions: list[dict[str, str]] = []

    if missing_required:
        top_missing = ", ".join(missing_required[:5])
        suggestions.append(
            {
                "priority": "high",
                "title": "Add Missing Core Role Skills",
                "detail": (
                    f"Your resume is missing key {role_title} requirements: {top_missing}. "
                    "Add hands-on coursework, projects, or internships demonstrating these skills "
                    "and list them clearly in your Technical Skills section."
                ),
            }
        )

    if missing_preferred:
        top_bonus = ", ".join(missing_preferred[:4])
        suggestions.append(
            {
                "priority": "medium",
                "title": "Strengthen Competitive Edge with Bonus Skills",
                "detail": (
                    f"Consider building proficiency in {top_bonus} to stand out from other "
                    f"{role_title} applicants and boost your preferred-skill score."
                ),
            }
        )

    if semantic_pct < 45:
        suggestions.append(
            {
                "priority": "medium",
                "title": "Align Resume Keywords with Role Terminology",
                "detail": (
                    f"Your TF-IDF keyword similarity is {semantic_pct:.1f}%. Mirror domain phrases "
                    f"from {role_title} descriptions naturally inside project bullets and your summary."
                ),
            }
        )

    if not contact["has_github"] or not contact["has_linkedin"]:
        missing_links = []
        if not contact["has_github"]:
            missing_links.append("GitHub")
        if not contact["has_linkedin"]:
            missing_links.append("LinkedIn")
        suggestions.append(
            {
                "priority": "medium",
                "title": f"Include {' and '.join(missing_links)} Profile Link(s)",
                "detail": (
                    "Recruiters rely on clickable portfolio links to verify your code and background. "
                    f"Add your {' and '.join(missing_links)} URL in the resume header."
                ),
            }
        )

    if not contact["has_email"] or not contact["has_phone"]:
        suggestions.append(
            {
                "priority": "high",
                "title": "Complete Essential Contact Information",
                "detail": "Ensure both a professional email address and phone number are clearly visible at the top.",
            }
        )

    if not education["detected"]:
        suggestions.append(
            {
                "priority": "high",
                "title": "Add a Clear Education Section",
                "detail": "Include your degree name, college/university, graduation year, and CGPA/percentage.",
            }
        )

    if not experience["has_projects"] and not experience["detected"]:
        suggestions.append(
            {
                "priority": "high",
                "title": "Add Hands-On Projects or Internship Experience",
                "detail": (
                    f"Showcase 2–3 practical {role_title} projects detailing the tech stack used, "
                    "problem solved, and measurable results achieved."
                ),
            }
        )

    if quality["quantified_metrics_count"] == 0:
        suggestions.append(
            {
                "priority": "medium",
                "title": "Quantify Your Achievements with Numbers",
                "detail": (
                    "Add metrics such as percentages, latency reductions, dataset sizes, or user counts "
                    "(e.g., 'Improved query speed by 30%' or 'Built an app serving 400+ students')."
                ),
            }
        )

    if len(quality["action_verbs_found"]) < 3:
        suggestions.append(
            {
                "priority": "low",
                "title": "Start Bullet Points with Strong Action Verbs",
                "detail": (
                    "Begin bullets with impactful verbs like Developed, Engineered, Optimized, "
                    "Automated, Analyzed, or Deployed instead of passive phrases."
                ),
            }
        )

    if quality["word_count"] < 180:
        suggestions.append(
            {
                "priority": "medium",
                "title": "Expand Technical Detail",
                "detail": (
                    f"Your resume has only ~{quality['word_count']} words. Aim for 300–700 focused words "
                    "covering skills, projects, outcomes, and education."
                ),
            }
        )

    if not experience["has_certifications"]:
        suggestions.append(
            {
                "priority": "low",
                "title": "Highlight Relevant Certifications",
                "detail": (
                    f"Adding 1–2 recognized certifications aligned with {role_title} adds credibility "
                    "for fresher and early-career resumes."
                ),
            }
        )

    if not suggestions:
        suggestions.append(
            {
                "priority": "low",
                "title": "Strong Role Alignment — Keep Tailoring",
                "detail": (
                    "Your resume covers the core requirements well. Tailor your top summary line and "
                    "project bullets for each specific company before applying."
                ),
            }
        )

    priority_order = {"high": 0, "medium": 1, "low": 2}
    suggestions.sort(key=lambda item: priority_order.get(item["priority"], 3))
    return suggestions


def _verdict_for_score(score: float) -> dict[str, str]:
    if score >= 80:
        return {"label": "Strong Match", "level": "excellent"}
    if score >= 62:
        return {"label": "Good Match", "level": "good"}
    if score >= 42:
        return {"label": "Moderate Match", "level": "moderate"}
    return {"label": "Needs Improvement", "level": "weak"}


def analyze_resume_text(
    resume_text: str,
    role_name: str | None = None,
    custom_jd: str | None = None,
    source_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Run the complete real NLP & TF-IDF analysis pipeline against either a
    preset job role or a custom pasted job description.
    """
    if not resume_text or len(resume_text.strip()) < 40:
        raise ValueError("Resume text is too short to analyze meaningfully.")

    if custom_jd and custom_jd.strip():
        jd_clean = custom_jd.strip()
        jd_skills = extract_skills(jd_clean)["skills"]
        if len(jd_skills) >= 2:
            required_skills = jd_skills[:10]
            preferred_skills = jd_skills[10:18]
        else:
            required_skills = jd_skills
            preferred_skills = []
        target_title = "Custom Job Description"
        target_summary = (
            "Dynamically analyzed using your pasted Job Description via TF-IDF similarity "
            "and NLP skill matching."
        )
        target_text = jd_clean
        is_custom = True
    else:
        if not role_name or role_name not in JOB_ROLES:
            raise ValueError("Please select a valid target job role from the list.")
        role_info = JOB_ROLES[role_name]
        required_skills = list(role_info["required_skills"])
        preferred_skills = list(role_info["preferred_skills"])
        target_title = role_info["title"]
        target_summary = role_info["summary"]
        target_text = " ".join(
            [
                role_info["profile_text"],
                " ".join(required_skills),
                " ".join(preferred_skills),
            ]
        )
        is_custom = False

    sections = _split_sections(resume_text)
    skill_info = extract_skills(resume_text)
    detected_skills: list[str] = skill_info["skills"]
    detected_set = {s.lower() for s in detected_skills}

    contact = extract_contact_and_links(resume_text)
    education = extract_education(resume_text, sections)
    experience = extract_experience(resume_text, sections)
    entities = extract_named_entities(resume_text)
    quality = _evaluate_resume_quality(resume_text, contact, education, experience)

    matched_required = [s for s in required_skills if s.lower() in detected_set]
    missing_required = [s for s in required_skills if s.lower() not in detected_set]
    matched_preferred = [s for s in preferred_skills if s.lower() in detected_set]
    missing_preferred = [s for s in preferred_skills if s.lower() not in detected_set]

    tfidf_result = compute_tfidf_similarity(resume_text, target_text)
    raw_cos = tfidf_result["cosine_similarity"]

    # Map real cosine similarity (typically 0.05–0.65 for resume vs. role profile) to 0–100%
    semantic_pct = round(min(raw_sim_to_pct(raw_cos), 100.0), 1)

    req_pct = (
        round((len(matched_required) / len(required_skills)) * 100.0, 1)
        if required_skills
        else semantic_pct
    )
    pref_pct = (
        round((len(matched_preferred) / len(preferred_skills)) * 100.0, 1)
        if preferred_skills
        else req_pct
    )
    quality_pct = quality["score"]

    # Transparent weighted composite score (sums to 100%)
    if is_custom and not required_skills:
        overall_score = round((0.75 * semantic_pct) + (0.25 * quality_pct), 1)
    else:
        overall_score = round(
            (0.50 * req_pct)
            + (0.25 * semantic_pct)
            + (0.15 * pref_pct)
            + (0.10 * quality_pct),
            1,
        )
    overall_score = max(0.0, min(100.0, overall_score))

    verdict = _verdict_for_score(overall_score)
    suggestions = _build_suggestions(
        role_title=target_title,
        missing_required=missing_required,
        missing_preferred=missing_preferred,
        contact=contact,
        education=education,
        experience=experience,
        quality=quality,
        semantic_pct=semantic_pct,
    )

    engines = get_engine_status()
    if source_meta and source_meta.get("extractor"):
        engines["pdf_extractor"] = source_meta["extractor"]

    return {
        "target_role": target_title,
        "target_summary": target_summary,
        "is_custom_jd": is_custom,
        "match_score": overall_score,
        "verdict": verdict["label"],
        "verdict_level": verdict["level"],
        "breakdown": {
            "required_skills_score": req_pct,
            "semantic_similarity_score": semantic_pct,
            "preferred_skills_score": pref_pct,
            "quality_score": quality_pct,
            "raw_cosine_similarity": round(raw_cos, 4),
        },
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "detected_skills": detected_skills,
        "skills_by_category": skill_info["by_category"],
        "top_keywords": tfidf_result["top_keywords"],
        "contact": contact,
        "education": education,
        "experience": experience,
        "entities": entities,
        "quality": quality,
        "suggestions": suggestions,
        "word_count": quality["word_count"],
        "text_preview": resume_text[:650].strip(),
        "engines": engines,
        "meta": source_meta or {},
    }


def raw_sim_to_pct(raw_cosine: float) -> float:
    """Scale TF-IDF cosine similarity (0..0.60 realistic range) smoothly to 0..100%."""
    if raw_cosine <= 0:
        return 0.0
    return (raw_cosine / 0.58) * 100.0
