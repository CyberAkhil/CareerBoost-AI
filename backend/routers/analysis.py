"""
Analysis Router — Orchestrates the RAG + LLM pipeline to generate full placement analysis.
"""
from fastapi import APIRouter, HTTPException
from models.schemas import AnalysisRequest, AnalysisResponse
from services.pdf_parser import extract_skills_from_text
from services.llm_service import generate_analysis
from db.vector_store import retrieve_company_context

router = APIRouter()


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(request: AnalysisRequest):
    """
    Full placement analysis pipeline:
    1. Extract skills from resume text
    2. Retrieve company context via RAG (TF-IDF vector store)
    3. Call LLM (Gemini) with context + resume
    4. Return structured analysis
    """
    if not request.resume_text or len(request.resume_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Resume text is too short or missing.")

    if not request.company_name:
        raise HTTPException(status_code=400, detail="Company name is required.")

    # Step 1: Extract skills from resume
    detected_skills = extract_skills_from_text(request.resume_text)

    # Step 2: RAG retrieval — get company-specific context
    company_context = retrieve_company_context(
        company_name=request.company_name,
        query=f"interview questions skills requirements {request.company_name}",
        n_results=6,
    )

    # Step 3: LLM analysis
    try:
        raw_result = await generate_analysis(
            resume_text=request.resume_text,
            company_name=request.company_name,
            company_context=company_context,
            detected_skills=detected_skills,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")

    # Step 4: Build validated response
    try:
        # Merge ATS score from request context if available
        response = AnalysisResponse(
            session_id=request.session_id,
            company_name=request.company_name,
            target_role=raw_result.get("target_role", f"Software Engineer at {request.company_name}"),
            resume_score=raw_result.get("resume_score", 65),
            ats_score=raw_result.get("ats_score", request.ats_score if hasattr(request, "ats_score") else 70),
            matched_skills=raw_result.get("matched_skills", []),
            missing_skills=raw_result.get("missing_skills", []),
            shortlisting_probability=raw_result.get("shortlisting_probability", "Medium"),
            suggestions=raw_result.get("suggestions", []),
            interview_questions=raw_result.get("interview_questions", []),
            reviews_summary=raw_result.get("reviews_summary", {}),
            roadmap=raw_result.get("roadmap", []),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Response validation failed: {str(e)}")

    return response
