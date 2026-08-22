"""
PDF Parser — Extracts text and validates that the uploaded PDF is a resume.
"""
import pymupdf as fitz  # PyMuPDF
import re
from typing import Any, Tuple


# ── Resume Detection ─────────────────────────────────────────────────────────

# Strong signals that the document is a resume
RESUME_SECTION_KEYWORDS = [
    "education", "academic", "qualification",
    "experience", "internship", "work experience", "employment",
    "skills", "technical skills", "core competencies",
    "projects", "personal projects", "academic projects",
    "certifications", "achievements", "awards",
    "objective", "summary", "profile", "about me",
    "extracurricular", "activities", "publications",
    "references", "declaration",
    "b.tech", "b.e.", "bachelor", "master", "m.tech", "mca", "bca",
    "cgpa", "gpa", "percentage", "10th", "12th", "ssc", "hsc",
    "curriculum vitae", "resume", "cv",
]

# Signals that strongly suggest it is NOT a resume
NON_RESUME_SIGNALS = [
    "invoice", "bill to", "total amount", "tax invoice", "gst number",
    "purchase order", "receipt", "payment", "bank statement",
    "terms and conditions", "disclaimer", "legal notice",
    "chapter ", "contents\n", "bibliography", "references\n1.",
    "abstract", "keywords:", "doi:", "published in",   # research papers
    "menu", "item", "quantity", "price", "subtotal",   # menus / invoices
    "patient name", "diagnosis", "prescription",       # medical docs
    "to whom it may concern",                          # letters (not always resume)
    "hereby certify",                                  # certificates
]

CONTACT_PATTERNS = [
    r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}",     # email
    r"(\+91[\s\-]?)?[6-9]\d{9}",           # Indian phone
    r"linkedin\.com/in/\S+",               # LinkedIn
    r"github\.com/\S+",                    # GitHub
]


def detect_resume(text: str) -> Tuple[bool, str]:
    """
    Analyse extracted text and determine if the PDF is a resume.

    Returns:
        (is_resume: bool, reason: str)
    """
    text_lower = text.lower()

    # ── 1. Hard reject: explicit non-resume signals ───────────────────────────
    for signal in NON_RESUME_SIGNALS:
        if signal in text_lower:
            return False, (
                f"This PDF looks like a '{signal.strip()}' document, not a resume. "
                "Please upload your actual resume."
            )

    # ── 2. Score based on resume section keywords ─────────────────────────────
    section_hits = sum(1 for kw in RESUME_SECTION_KEYWORDS if kw in text_lower)

    # ── 3. Contact information signals ───────────────────────────────────────
    contact_hits = sum(
        1 for pattern in CONTACT_PATTERNS
        if re.search(pattern, text, re.IGNORECASE)
    )

    # ── 4. Word count check ───────────────────────────────────────────────────
    word_count = len(text.split())

    # Decision logic:
    # A resume should have at least 2 section keywords OR contact info + 1 section keyword
    if section_hits >= 3:
        return True, "Resume detected successfully."

    if section_hits >= 1 and contact_hits >= 1:
        return True, "Resume detected successfully."

    if section_hits >= 2 and word_count >= 100:
        return True, "Resume detected successfully."

    # Not enough resume signals
    if section_hits == 0 and contact_hits == 0:
        return False, (
            "This PDF doesn't appear to be a resume. No resume sections "
            "(Education, Experience, Skills, Projects) or contact information were found. "
            "Please upload your actual resume."
        )

    if word_count < 80:
        return False, (
            "This PDF is too short to be a valid resume. "
            "Please upload your complete resume."
        )

    # Borderline — give benefit of the doubt but warn
    return True, "Resume detected (low confidence — ensure your resume has clear section headers)."


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF file."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    full_text = []
    for page in doc:
        full_text.append(page.get_text("text"))
    doc.close()
    return "\n".join(full_text).strip()


def extract_skills_from_text(text: str) -> list[str]:
    """
    Simple keyword-based skill extractor.
    Returns a list of recognized technology/skill keywords found in the resume.
    """
    known_skills = [
        # Programming languages
        "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#", "Go",
        "Rust", "Swift", "Kotlin", "Ruby", "PHP", "Scala", "R", "MATLAB",
        # Web
        "React", "Angular", "Vue", "Next.js", "Node.js", "Express", "Django",
        "FastAPI", "Flask", "Spring Boot", "REST API", "GraphQL", "HTML", "CSS",
        # Data / ML
        "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
        "TensorFlow", "PyTorch", "Keras", "scikit-learn", "Pandas", "NumPy",
        "Matplotlib", "Seaborn", "Hugging Face", "LLM", "RAG",
        # Data Engineering
        "SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch",
        "Apache Spark", "Kafka", "Hadoop", "dbt", "Airflow", "ETL",
        # Cloud / DevOps
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD", "Jenkins",
        "GitHub Actions", "Terraform", "Ansible", "Linux", "Bash",
        # Tools
        "Git", "GitHub", "Jira", "Figma", "Postman", "VS Code",
        # CS concepts
        "Data Structures", "Algorithms", "DSA", "System Design", "OOP",
        "Operating Systems", "Computer Networks", "DBMS",
        # Soft skills / extras
        "Agile", "Scrum", "Communication", "Leadership", "Problem Solving",
    ]
    text_lower = text.lower()
    found = []
    for skill in known_skills:
        # Word boundaries prevent one-letter skills such as C and R from being
        # reported merely because a word like "Career" appears in the resume.
        if re.search(rf"(?<!\w){re.escape(skill.lower())}(?!\w)", text_lower):
            found.append(skill)
    return list(dict.fromkeys(found))  # preserve order, remove dups


# ── Structured extraction ───────────────────────────────────────────────────

SECTION_ALIASES = {
    "education": ("education", "academic background", "qualifications"),
    "experience": ("experience", "work experience", "employment", "internships", "internship"),
    "projects": ("projects", "personal projects", "academic projects"),
    "certifications": ("certifications", "certificates", "courses"),
    "achievements": ("achievements", "awards", "accomplishments"),
    "skills": ("skills", "technical skills", "core competencies", "technologies"),
}


def _is_heading(line: str) -> str | None:
    cleaned = re.sub(r"[:|]", "", line).strip().lower()
    for section, aliases in SECTION_ALIASES.items():
        if cleaned in aliases:
            return section
    return None


def _section_lines(text: str) -> dict[str, list[str]]:
    """Split a text resume by explicit section headings without guessing data."""
    sections: dict[str, list[str]] = {name: [] for name in SECTION_ALIASES}
    active: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        heading = _is_heading(line)
        if heading:
            active = heading
            continue
        if active and line:
            sections[active].append(line)
    return sections


def _clean_bullets(lines: list[str]) -> list[str]:
    return [re.sub(r"^[\u2022\u25cf\u25aa\u25e6*\-]+\s*", "", line).strip() for line in lines if line.strip()]


def _extract_education(lines: list[str]) -> list[dict[str, Any]]:
    records = []
    year_pattern = re.compile(r"\b(?:19|20)\d{2}(?:\s*[-–]\s*(?:19|20)?\d{2}|\s*[–-]\s*Present)?\b", re.I)
    score_pattern = re.compile(r"\b(?:cgpa|gpa|percentage)\s*[:\-]?\s*[\d.]+%?\b|\b\d(?:\.\d{1,2})?\s*/\s*10\b", re.I)
    degree_pattern = re.compile(r"\b(?:b\.?tech|b\.?e\.?|bachelor|m\.?tech|m\.?e\.?|master|bca|mca|bsc|msc|diploma)\b", re.I)
    for line in _clean_bullets(lines):
        if not (degree_pattern.search(line) or year_pattern.search(line)):
            continue
        year = year_pattern.search(line)
        score = score_pattern.search(line)
        qualification = degree_pattern.search(line)
        institution = line
        for match in (year, score, qualification):
            if match:
                institution = institution.replace(match.group(0), " ")
        institution = re.sub(r"\s{2,}", " ", institution).strip(" ,-|") or line
        records.append({"institution": institution, "qualification": qualification.group(0) if qualification else None, "year": year.group(0) if year else None, "score": score.group(0) if score else None})
    return records[:5]


def _extract_projects(lines: list[str]) -> list[dict[str, Any]]:
    projects = []
    for line in _clean_bullets(lines):
        if len(line) < 3:
            continue
        parts = re.split(r"\s*(?:\||[-–:]|\u2014)\s*", line, maxsplit=1)
        name = parts[0].strip()
        description = parts[1].strip() if len(parts) > 1 and parts[1].strip() else None
        if len(name) > 100:
            if projects and not projects[-1].get("description"):
                projects[-1]["description"] = name
            continue
        projects.append({"name": name, "description": description, "technologies": extract_skills_from_text(" ".join(filter(None, (name, description))))})
    return projects[:8]


def _extract_experience(lines: list[str]) -> list[dict[str, Any]]:
    records = []
    date_pattern = re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+(?:19|20)\d{2}\s*[-–]\s*(?:Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+(?:19|20)\d{2})\b", re.I)
    for line in _clean_bullets(lines):
        if len(line) < 3:
            continue
        match = date_pattern.search(line)
        header = line[:match.start()].strip(" |-–") if match else line
        parts = re.split(r"\s*(?:\||[-–])\s*", header, maxsplit=1)
        records.append({"organization": parts[-1].strip(), "title": parts[0].strip() if len(parts) > 1 else None, "duration": match.group(0) if match else None, "highlights": []})
    return records[:8]


def parse_resume_structure(text: str) -> dict[str, Any]:
    """Return information directly evidenced by resume text and explicit headings."""
    sections = _section_lines(text)
    return {
        "skills": extract_skills_from_text(text),
        "education": _extract_education(sections["education"]),
        "experience": _extract_experience(sections["experience"]),
        "projects": _extract_projects(sections["projects"]),
        "certifications": _clean_bullets(sections["certifications"])[:10],
        "achievements": _clean_bullets(sections["achievements"])[:10],
        "detected_sections": [name for name, lines in sections.items() if lines],
    }
