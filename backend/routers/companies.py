"""
Companies Router — Returns list of supported companies for the frontend selector.
"""
import json
from pathlib import Path
from fastapi import APIRouter
from models.schemas import CompanyInfo

router = APIRouter()

_COMPANIES_CACHE = None


def _load_companies() -> list[dict]:
    global _COMPANIES_CACHE
    if _COMPANIES_CACHE is None:
        seed_path = Path(__file__).parent.parent / "data" / "company_seed.json"
        with open(seed_path, "r", encoding="utf-8") as f:
            _COMPANIES_CACHE = json.load(f)
    return _COMPANIES_CACHE


@router.get("/companies", response_model=list[CompanyInfo])
async def get_companies():
    """Return all available companies for the company selection screen."""
    companies_raw = _load_companies()
    result = []
    for c in companies_raw:
        result.append(
            CompanyInfo(
                id=c["id"],
                name=c["name"],
                logo_initial=c["name"][0],
                color=c["color"],
                description=c["description"],
                roles=c["roles"],
                avg_package_lpa=c["avg_package_lpa"],
                difficulty=c["difficulty"],
                rounds=c["rounds"],
                required_skills=c["required_skills"],
            )
        )
    return result
