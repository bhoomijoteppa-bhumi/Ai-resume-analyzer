"""
NLP and Resume Analysis Engine for AI Resume Analyzer.
Extracts PDF text, detects technical skills, identifies education & experience,
computes TF-IDF cosine similarity and weighted matching scores, and generates
actionable improvement suggestions.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from pypdf import PdfReader

from sample_data import ACTION_VERBS, JOB_ROLES, SKILL_CATALOG

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "were",
    "will", "with", "using", "used", "into", "over", "across", "during", "through",
    "this", "their", "our", "your", "you", "i", "we", "they", "etc", "via",
}


def extract_text_from_pdf(file_path: str) -> dict[str, Any]:
    """Extract text and page metadata from an uploaded PDF file."""
    try:
        reader = PdfReader(file_path)
    except Exception as exc:
        raise ValueError(
            "Unable to read this file as a valid PDF. Please verify the file is not corrupted."
        ) from exc

    if reader.is_encrypted:
        try:
            decrypt_result = reader.decrypt("")
            if decrypt_result == 0:
                raise ValueError(
                    "This PDF is password-protected. Please upload an unlocked PDF resume."
                )
        except Exception as exc:
            raise ValueError(
                "This PDF is encrypted or password-protected. Please upload an unlocked PDF."
            ) from exc

    page_count = len(reader.pages)
    if page_count == 0:
        raise ValueError("The uploaded PDF has no pages.")

    pages_text: list[str] = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages_text.append(extracted)

    raw_text = "\n".join(pages_text)
    cleaned_lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    cleaned_text = "\n".join(line for line in cleaned_lines if line)

    if len(cleaned_text.strip()) < 40:
        raise ValueError(
            "No selectable text could be extracted from this PDF. "
            "It appears to be an image-only or scanned PDF. Please export your resume as a text-based PDF."
        )

    return {
        "text": cleaned_text,
        "page_count": page_count,
    }


def _compile_alias_pattern(alias: str) -> re.Pattern[str]:
    """Build a boundary-safe regex pattern for skill aliases like C++, C#, Node.js."""
    escaped = re.escape(alias.lower())
    return re.compile(rf"(?<![a-z0-9_+#.]){escaped}(?![a-z0-9_+#.])", re.IGNORECASE)


_COMPILED_SKILLS: dict[str, tuple[str, list[re.Pattern[str]]]] = {
    skill: (
        meta["category"],
        [_compile_alias_pattern(alias) for alias in meta["aliases"]],
    )
    for skill, meta in SKILL_CATALOG.items()
}


def extract_skills(text: str) -> dict[str, Any]:
    """Detect technical and domain skills grouped by category."""
    detected_skills: list[str] = []
    by_category: dict[str, list[str]] = {}

    for skill, (category, patterns) in _COMPILED_SKILLS.items():
        if any(pattern.search(text) for pattern in patterns):
            detected_skills.append(skill)
            by_category.setdefault(category, []).append(skill)

    return {
        "skills": detected_skills,
        "by_category": by_category,
    }


def extract_contact_and_links(text: str) -> dict[str, Any]:
    """Identify email, phone number, GitHub, LinkedIn, and portfolio links."""
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4}", text)
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_.-]+", text, re.IGNORECASE)
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+", text, re.IGNORECASE)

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
    """Split resume text into logical sections using common section headings."""
    section_headers = {
        "summary": {"summary", "profile", "objective", "about", "about me", "career objective"},
        "skills": {"skills", "technical skills", "core competencies", "technologies", "tech stack"},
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
    """Identify education qualifications, institutions, years, and grades."""
    degree_pattern = re.compile(
        r"\b(b\.?\s?tech|m\.?\s?tech|b\.?\s?e\.?|m\.?\s?e\.?|b\.?\s?sc|m\.?\s?sc|"
        r"bca|mca|bba|mba|ph\.?d|bachelor(?:'s)?|master(?:'s)?|diploma|"
        r"higher secondary|senior secondary|secondary|hsc|ssc|12th|10th)\b",
        re.IGNORECASE,
    )
    institution_pattern = re.compile(
        r"\b(university|institute|college|school|academy|polytechnic|iit|nit)\b",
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
            if institution_pattern.search(next_line) or year_pattern.search(next_line) or gpa_pattern.search(next_line):
                combined = f"{line} — {next_line}"

        clean_key = combined[:80].lower()
        if clean_key in seen_titles:
            continue
        seen_titles.add(clean_key)

        years = year_pattern.findall(combined)
        year_label = f"{years[0]} - {years[-1]}" if len(years) >= 2 else (years[0] if years else "Year not specified")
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
            else ("Education section found, add clear degree and year details." if edu_lines else "No formal education section clearly detected.")
        ),
    }


def extract_experience(text: str, sections: dict[str, list[str]]) -> dict[str, Any]:
    """Identify work experience, internships, projects, certifications, and estimated level."""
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
    explicit_years = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?experience", text, re.IGNORECASE)

    exp_lines = sections.get("experience", [])
    experience_entries: list[str] = []
    for line in exp_lines:
        clean = line.lstrip("•-* ").strip()
        if not clean:
            continue
        if role_keywords.search(clean) or date_range_pattern.search(clean) or not line.startswith(("-", "•", "*")):
            if len(clean) >= 12 and clean not in experience_entries:
                experience_entries.append(clean)

    if not experience_entries:
        for line in text.splitlines():
            clean = line.lstrip("•-* ").strip()
            if role_keywords.search(clean) and date_range_pattern.search(clean) and len(clean) >= 14:
                if clean not in experience_entries:
                    experience_entries.append(clean)

    # Estimate years of experience
    estimated_years = 0.0
    if explicit_years:
        estimated_years = max(float(y) for y in explicit_years)
    else:
        for start_y, end_y in date_range_pattern.findall(" ".join(exp_lines) if exp_lines else text):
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

    # Projects
    project_lines = sections.get("projects", [])
    projects: list[str] = []
    for line in project_lines:
        clean = line.lstrip("•-* ").strip()
        if not clean:
            continue
        is_numbered_or_header = bool(re.match(r"^\d+[\.)]\s+", clean)) or not line.startswith(("-", "•", "*"))
        if is_numbered_or_header and len(clean) >= 8:
            projects.append(clean)

    # Certifications
    cert_lines = [line.lstrip("•-* ").strip() for line in sections.get("certifications", []) if len(line.strip()) > 6]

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


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9+#.]{2,}", text.lower())
    return [tok for tok in tokens if tok not in STOPWORDS]


def compute_tfidf_similarity(resume_text: str, target_text: str) -> float:
    """
    Compute pure-Python TF-IDF Cosine Similarity between the resume text
    and the target job role / job description text (returns 0.0 to 1.0).
    """
    docs = [_tokenize(resume_text), _tokenize(target_text)]
    if not docs[0] or not docs[1]:
        return 0.0

    vocab = set(docs[0]) | set(docs[1])
    num_docs = 2
    df = {term: sum(1 for doc in docs if term in doc) for term in vocab}
    idf = {term: math.log((num_docs + 1) / (df[term] + 1)) + 1.0 for term in vocab}

    vectors: list[dict[str, float]] = []
    for doc in docs:
        counts = Counter(doc)
        total = len(doc)
        vec = {term: (counts[term] / total) * idf[term] for term in counts}
        vectors.append(vec)

    v1, v2 = vectors
    dot = sum(v1.get(term, 0.0) * v2.get(term, 0.0) for term in vocab)
    norm1 = math.sqrt(sum(val * val for val in v1.values()))
    norm2 = math.sqrt(sum(val * val for val in v2.values()))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


def _generate_suggestions(
    *,
    role_title: str,
    missing_required: list[str],
    missing_preferred: list[str],
    education: dict[str, Any],
    experience: dict[str, Any],
    contact: dict[str, Any],
    word_count: int,
    action_verbs_found: list[str],
    quantified_count: int,
) -> list[dict[str, str]]:
    """Build prioritized, actionable resume improvement suggestions."""
    suggestions: list[dict[str, str]] = []

    if missing_required:
        top_missing = ", ".join(missing_required[:5])
        suggestions.append(
            {
                "priority": "High",
                "title": f"Add core {role_title} skills",
                "detail": (
                    f"Your resume is missing key required skills: {top_missing}. "
                    "If you have practiced these, list them in your Technical Skills section and reference them inside project bullets."
                ),
            }
        )

    if missing_preferred:
        bonus_list = ", ".join(missing_preferred[:4])
        suggestions.append(
            {
                "priority": "Medium",
                "title": "Strengthen your profile with bonus skills",
                "detail": (
                    f"Adding familiarity with {bonus_list} will make your resume stand out against other {role_title} candidates."
                ),
            }
        )

    if quantified_count < 2:
        suggestions.append(
            {
                "priority": "High",
                "title": "Quantify project and internship impact",
                "detail": (
                    "Include measurable outcomes such as percentages, user counts, speed improvements, or dataset sizes "
                    "(e.g., 'Reduced API response time by 35%' or 'Analyzed 50,000+ records')."
                ),
            }
        )

    if not experience["has_projects"]:
        suggestions.append(
            {
                "priority": "High",
                "title": "Add a dedicated Projects section",
                "detail": (
                    "For college students and freshers, 2–3 well-explained technical projects with tech stack tags strongly boost recruiter confidence."
                ),
            }
        )

    if not experience["detected"]:
        suggestions.append(
            {
                "priority": "Medium",
                "title": "Highlight internships, freelance, or lab work",
                "detail": (
                    "No dedicated Experience section was detected. Include internships, open-source contributions, or hackathon roles under an Experience heading."
                ),
            }
        )

    if not education["detected"]:
        suggestions.append(
            {
                "priority": "High",
                "title": "Clarify Education details",
                "detail": (
                    "Ensure your degree name, college/university, graduation year, and CGPA/percentage appear clearly under an Education heading."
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
                "priority": "Medium",
                "title": f"Include {' and '.join(missing_links)} profile link(s)",
                "detail": (
                    "Recruiters and ATS systems look for clickable GitHub and LinkedIn links in the header to verify code samples and professional background."
                ),
            }
        )

    if len(action_verbs_found) < 4:
        suggestions.append(
            {
                "priority": "Tip",
                "title": "Start bullet points with strong action verbs",
                "detail": (
                    "Use impactful verbs like Developed, Architected, Automated, Optimized, and Integrated rather than passive phrases like 'Responsible for'."
                ),
            }
        )

    if word_count < 160:
        suggestions.append(
            {
                "priority": "Medium",
                "title": "Expand resume detail",
                "detail": (
                    f"Your resume has only {word_count} words. Aim for 300–550 words on a clean 1-page layout with clear bullet points."
                ),
            }
        )
    elif word_count > 850:
        suggestions.append(
            {
                "priority": "Tip",
                "title": "Tighten resume length for ATS readability",
                "detail": (
                    f"Your resume is {word_count} words long. Keep early-career resumes concise (1 page, ~350–600 words) focused on relevant skills."
                ),
            }
        )

    if not suggestions:
        suggestions.append(
            {
                "priority": "Tip",
                "title": "Strong overall alignment!",
                "detail": (
                    "Your resume covers the core requirements well. Tailor your summary to the exact company job posting before submitting."
                ),
            }
        )

    return suggestions


def analyze_resume_text(
    text: str,
    *,
    role_name: str | None = None,
    custom_jd: str | None = None,
    source_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run the complete NLP & scoring pipeline on extracted resume text."""
    cleaned_text = text.strip()
    if len(cleaned_text) < 40:
        raise ValueError("Resume text is too short to analyze. Please provide a complete resume.")

    use_custom_jd = bool(custom_jd and custom_jd.strip())
    if use_custom_jd:
        jd_text = custom_jd.strip()
        jd_skills = extract_skills(jd_text)["skills"]
        if not jd_skills:
            # Fallback to token keywords if custom JD didn't list standard catalog skills
            role_title = role_name or "Custom Job Role"
            required_skills = []
            preferred_skills = []
        else:
            role_title = role_name.strip() if role_name and role_name.strip() else "Custom Job Description"
            split_idx = max(1, math.ceil(len(jd_skills) * 0.7))
            required_skills = jd_skills[:split_idx]
            preferred_skills = jd_skills[split_idx:]
        target_profile_text = jd_text
        role_summary = "Evaluated dynamically against your pasted custom Job Description."
        role_category = "Custom Target"
    else:
        if not role_name or role_name not in JOB_ROLES:
            raise ValueError("Please select a valid target job role.")
        role_info = JOB_ROLES[role_name]
        role_title = role_info["title"]
        role_summary = role_info["summary"]
        role_category = role_info["category"]
        required_skills = role_info["required_skills"]
        preferred_skills = role_info["preferred_skills"]
        target_profile_text = role_info["profile_text"] + " " + " ".join(required_skills + preferred_skills)

    # 1. Extract skills, contact, sections, education, experience
    skill_result = extract_skills(cleaned_text)
    detected_set = set(skill_result["skills"])
    contact = extract_contact_and_links(cleaned_text)
    sections = _split_sections(cleaned_text)
    education = extract_education(cleaned_text, sections)
    experience = extract_experience(cleaned_text, sections)

    # 2. Match required and preferred skills
    matched_required = [s for s in required_skills if s in detected_set]
    missing_required = [s for s in required_skills if s not in detected_set]
    matched_preferred = [s for s in preferred_skills if s in detected_set]
    missing_preferred = [s for s in preferred_skills if s not in detected_set]

    # 3. Calculate sub-scores
    required_pct = (
        round((len(matched_required) / len(required_skills)) * 100)
        if required_skills
        else None
    )
    preferred_pct = (
        round((len(matched_preferred) / len(preferred_skills)) * 100)
        if preferred_skills
        else None
    )

    raw_cosine = compute_tfidf_similarity(cleaned_text, target_profile_text)
    # Scale cosine similarity realistically (0.45+ cosine between a role blurb & full resume is strong)
    semantic_score = min(100, round((raw_cosine / 0.45) * 100))

    # Completeness & quality score (0-100)
    words = re.findall(r"\b\w+\b", cleaned_text)
    word_count = len(words)
    lower_text = cleaned_text.lower()
    action_verbs_found = [
        verb for verb in ACTION_VERBS if re.search(rf"\b{verb}\b", lower_text)
    ]
    quantified_matches = re.findall(r"\b\d+(?:\.\d+)?\s*(?:%|\+|x|k|m|hours?|hrs?|users?|students?|records?)\b", lower_text)

    completeness_points = 0
    if contact["has_email"]:
        completeness_points += 15
    if contact["has_github"] or contact["has_linkedin"]:
        completeness_points += 15
    if education["detected"]:
        completeness_points += 25
    if experience["detected"] or experience["has_projects"]:
        completeness_points += 25
    if len(action_verbs_found) >= 3:
        completeness_points += 10
    if len(quantified_matches) >= 2:
        completeness_points += 10
    completeness_score = min(100, completeness_points)

    # Weighted Overall Matching Score
    if required_pct is not None and preferred_pct is not None:
        overall_score = round(
            0.50 * required_pct
            + 0.25 * semantic_score
            + 0.15 * preferred_pct
            + 0.10 * completeness_score
        )
    elif required_pct is not None:
        overall_score = round(
            0.60 * required_pct
            + 0.25 * semantic_score
            + 0.15 * completeness_score
        )
    else:
        overall_score = round(0.75 * semantic_score + 0.25 * completeness_score)

    overall_score = max(0, min(100, overall_score))

    if overall_score >= 80:
        verdict = "Excellent Match"
        verdict_tone = "success"
    elif overall_score >= 62:
        verdict = "Strong Match"
        verdict_tone = "primary"
    elif overall_score >= 42:
        verdict = "Moderate Match"
        verdict_tone = "warning"
    else:
        verdict = "Needs Improvement"
        verdict_tone = "danger"

    suggestions = _generate_suggestions(
        role_title=role_title,
        missing_required=missing_required,
        missing_preferred=missing_preferred,
        education=education,
        experience=experience,
        contact=contact,
        word_count=word_count,
        action_verbs_found=action_verbs_found,
        quantified_count=len(quantified_matches),
    )

    meta = source_meta or {}
    return {
        "role": role_title,
        "role_category": role_category,
        "role_summary": role_summary,
        "used_custom_jd": use_custom_jd,
        "overall_score": overall_score,
        "verdict": verdict,
        "verdict_tone": verdict_tone,
        "score_breakdown": {
            "required_skills_score": required_pct if required_pct is not None else semantic_score,
            "preferred_skills_score": preferred_pct if preferred_pct is not None else semantic_score,
            "semantic_similarity_score": semantic_score,
            "raw_cosine_similarity": round(raw_cosine, 3),
            "completeness_score": completeness_score,
        },
        "skills": {
            "total_detected": len(skill_result["skills"]),
            "all_detected": skill_result["skills"],
            "by_category": skill_result["by_category"],
            "matched_required": matched_required,
            "missing_required": missing_required,
            "matched_preferred": matched_preferred,
            "missing_preferred": missing_preferred,
        },
        "education": education,
        "experience": experience,
        "contact": contact,
        "metrics": {
            "word_count": word_count,
            "page_count": meta.get("page_count", 1),
            "filename": meta.get("filename", "Resume.pdf"),
            "source_type": meta.get("source_type", "PDF Upload"),
            "action_verbs_count": len(action_verbs_found),
            "action_verbs": action_verbs_found[:10],
            "quantified_metrics_count": len(quantified_matches),
        },
        "suggestions": suggestions,
        "extracted_preview": cleaned_text[:1800] + ("..." if len(cleaned_text) > 1800 else ""),
    }
