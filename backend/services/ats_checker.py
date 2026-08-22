"""
ATS Checker — Rule-based Applicant Tracking System compatibility scorer.
Checks resume text for standard ATS requirements and returns a score + feedback.
"""
import re
from typing import Tuple


# Expected section headers in a well-structured resume
REQUIRED_SECTIONS = {
    "education": ["education", "academic", "qualification", "degree"],
    "experience": ["experience", "work experience", "internship", "employment", "work history"],
    "skills": ["skills", "technical skills", "core competencies", "technologies"],
    "projects": ["project", "projects", "personal projects", "academic projects"],
    "contact": ["email", "phone", "linkedin", "github", "@"],
}

ATS_UNFRIENDLY_PATTERNS = [
    r"<table",          # HTML tables
    r"\|.*\|",          # Markdown/ASCII tables
    r"□|■|▪|•{3,}",    # Special bullet symbols
]

CONTACT_PATTERNS = [
    r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}",          # Email
    r"(\+?\d[\d\s\-().]{8,}\d)",                # Phone
    r"linkedin\.com/in/\S+",                     # LinkedIn
    r"github\.com/\S+",                          # GitHub
]


def check_ats_compatibility(resume_text: str) -> Tuple[int, list[str]]:
    """
    Evaluate ATS compatibility of a resume.
    Returns (score: int 0-100, feedback: List[str])
    """
    text_lower = resume_text.lower()
    score = 0
    max_score = 100
    feedback = []

    # ── 1. Section detection (40 points) ──────────────────────────────────────
    section_score = 0
    for section, keywords in REQUIRED_SECTIONS.items():
        if any(kw in text_lower for kw in keywords):
            section_score += 8
        else:
            if section == "contact":
                feedback.append("⚠️ Add clear contact information (email, phone, LinkedIn).")
            elif section == "skills":
                feedback.append("⚠️ Add a dedicated 'Skills' section for better ATS parsing.")
            elif section == "experience":
                feedback.append("⚠️ Add 'Experience' or 'Internship' section.")
            elif section == "education":
                feedback.append("⚠️ Add 'Education' section with your degree details.")
            elif section == "projects":
                feedback.append("⚠️ Add 'Projects' section to showcase your work.")
    score += min(section_score, 40)

    # ── 2. Contact info (20 points) ───────────────────────────────────────────
    contact_found = 0
    for pattern in CONTACT_PATTERNS:
        if re.search(pattern, resume_text, re.IGNORECASE):
            contact_found += 1
    contact_score = min(contact_found * 5, 20)
    if contact_score < 20:
        feedback.append("⚠️ Ensure your email, phone, and LinkedIn/GitHub are included.")
    score += contact_score

    # ── 3. Length check (15 points) ───────────────────────────────────────────
    word_count = len(resume_text.split())
    if 300 <= word_count <= 1000:
        score += 15
        feedback.append("✅ Resume length is optimal for ATS (300-1000 words).")
    elif word_count < 300:
        score += 5
        feedback.append("⚠️ Resume is too short. Add more details about projects and experience.")
    else:
        score += 8
        feedback.append("⚠️ Resume may be too long. ATS prefers concise 1-page resumes for freshers.")

    # ── 4. ATS unfriendly patterns (15 points) ────────────────────────────────
    unfriendly_found = False
    for pattern in ATS_UNFRIENDLY_PATTERNS:
        if re.search(pattern, resume_text):
            unfriendly_found = True
            break
    if not unfriendly_found:
        score += 15
        feedback.append("✅ No ATS-unfriendly formatting detected.")
    else:
        feedback.append("⚠️ Avoid tables, columns, or special characters — they confuse ATS parsers.")

    # ── 5. Action verbs (10 points) ───────────────────────────────────────────
    action_verbs = [
        "developed", "built", "designed", "implemented", "created", "managed",
        "led", "improved", "optimized", "delivered", "analyzed", "collaborated",
        "achieved", "launched", "automated", "integrated", "deployed",
    ]
    action_count = sum(1 for v in action_verbs if v in text_lower)
    if action_count >= 5:
        score += 10
        feedback.append("✅ Good use of action verbs to describe achievements.")
    elif action_count >= 2:
        score += 5
        feedback.append("⚠️ Use more action verbs (developed, implemented, designed) in bullet points.")
    else:
        feedback.append("⚠️ Start bullet points with strong action verbs to improve ATS scoring.")

    # Clamp and return
    score = max(0, min(score, max_score))
    return score, feedback
