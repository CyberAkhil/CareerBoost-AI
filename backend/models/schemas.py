"""
Pydantic schemas for CareerBoost AI
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class ShortlistingProbability(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class Difficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class QuestionType(str, Enum):
    TECHNICAL = "Technical"
    HR = "HR"
    SYSTEM_DESIGN = "System Design"
    APTITUDE = "Aptitude"


# ── Resume Upload ──────────────────────────────────────────────────────────────

class ResumeUploadResponse(BaseModel):
    session_id: str
    filename: str
    resume_text: str
    ats_score: int
    ats_feedback: List[str]
    parsed_resume: "ParsedResume"


class EducationRecord(BaseModel):
    institution: str
    qualification: Optional[str] = None
    year: Optional[str] = None
    score: Optional[str] = None


class ExperienceRecord(BaseModel):
    organization: str
    title: Optional[str] = None
    duration: Optional[str] = None
    highlights: List[str] = []


class ProjectRecord(BaseModel):
    name: str
    description: Optional[str] = None
    technologies: List[str] = []


class ParsedResume(BaseModel):
    skills: List[str]
    education: List[EducationRecord] = []
    experience: List[ExperienceRecord] = []
    projects: List[ProjectRecord] = []
    certifications: List[str] = []
    achievements: List[str] = []
    detected_sections: List[str]


# ── Analysis Request & Response ────────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    session_id: str
    resume_text: str
    company_name: str
    target_role: Optional[str] = None
    ats_score: Optional[int] = None


class InterviewQuestion(BaseModel):
    question: str
    answer: str
    type: QuestionType
    difficulty: Difficulty


class ReviewSummary(BaseModel):
    difficulty: Difficulty
    rounds: int
    avg_duration_days: int
    summary: str
    key_topics: List[str]
    tips: List[str]


class RoadmapWeek(BaseModel):
    week: int
    title: str
    focus_area: str
    tasks: List[str]
    resources: List[str]


class AnalysisResponse(BaseModel):
    session_id: str
    company_name: str
    target_role: str
    resume_score: int = Field(ge=0, le=100)
    ats_score: int = Field(ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    shortlisting_probability: ShortlistingProbability
    suggestions: List[str]
    interview_questions: List[InterviewQuestion]
    reviews_summary: ReviewSummary
    roadmap: List[RoadmapWeek]


# ── Companies ─────────────────────────────────────────────────────────────────

class CompanyInfo(BaseModel):
    id: str
    name: str
    logo_initial: str
    color: str
    description: str
    roles: List[str]
    avg_package_lpa: str
    difficulty: Difficulty
    rounds: int
    required_skills: List[str]

