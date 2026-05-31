from fastapi import APIRouter, HTTPException, Query
from src.core.models import ResearchReport, SearchQuery
from src.core.orchestrator import ResearchOrchestrator

router = APIRouter()
orchestrator = ResearchOrchestrator()

@router.get("/research", response_model=ResearchReport)
async def get_research_report(
    topic: str = Query(..., description="The topic to research"),
    max_results: int = Query(5, description="Maximum number of sources to evaluate")
):
    try:
        report = await orchestrator.conduct_research(topic, max_results=max_results)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research orchestration failed: {str(e)}")

@router.post("/research", response_model=ResearchReport)
async def post_research_report(query: SearchQuery):
    try:
        report = await orchestrator.conduct_research(query.topic, max_results=query.max_results)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research orchestration failed: {str(e)}")
