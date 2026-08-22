"""
Resume Router — Handles PDF upload, parsing, resume validation, and ATS checking.
"""
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from models.schemas import ResumeUploadResponse
from services.pdf_parser import extract_text_from_pdf, detect_resume, parse_resume_structure
from services.ats_checker import check_ats_compatibility

router = APIRouter()
UPLOAD_DIRECTORY = Path(__file__).parent.parent / "storage" / "resumes"


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """
    Accept a PDF resume, validate it is actually a resume,
    extract text, run ATS check, and return results.
    """
    # ── 1. File type check ────────────────────────────────────────────────────
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted. Please upload your resume in PDF format.",
        )

    if file.size and file.size > 5 * 1024 * 1024:  # 5MB limit
        raise HTTPException(status_code=400, detail="File size must be under 5MB.")

    # ── 2. Read & parse PDF ───────────────────────────────────────────────────
    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if not file_bytes.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    try:
        resume_text = extract_text_from_pdf(file_bytes)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    if not resume_text or len(resume_text.strip()) < 50:
        raise HTTPException(
            status_code=422,
            detail=(
                "Could not extract text from this PDF. "
                "If it's a scanned/image-based resume, please use a text-based PDF. "
                "Tip: Export your resume from Google Docs or MS Word as PDF."
            ),
        )

    # ── 3. Resume detection — is this actually a resume? ──────────────────────
    is_resume, detection_msg = detect_resume(resume_text)
    if not is_resume:
        raise HTTPException(
            status_code=422,
            detail=detection_msg,
        )

    # ── 4. ATS compatibility check ────────────────────────────────────────────
    ats_score, ats_feedback = check_ats_compatibility(resume_text)
    parsed_resume = parse_resume_structure(resume_text)

    # Add detection note to feedback if low confidence
    if "low confidence" in detection_msg:
        ats_feedback.insert(0, f"⚠️ {detection_msg}")

    # ── 5. Return results ─────────────────────────────────────────────────────
    session_id = str(uuid.uuid4())
    # Preserve the original using a generated identifier, never a client-controlled path.
    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIRECTORY / f"{session_id}.pdf").write_bytes(file_bytes)

    return ResumeUploadResponse(
        session_id=session_id,
        filename=file.filename,
        resume_text=resume_text,
        ats_score=ats_score,
        ats_feedback=ats_feedback,
        parsed_resume=parsed_resume,
    )
