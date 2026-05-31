from pydantic import BaseModel, Field
from typing import List, Optional

class SearchQuery(BaseModel):
    topic: str = Field(..., description="The research topic or keyword query")
    max_results: int = Field(default=5, description="Maximum number of results to fetch")

class SearchResult(BaseModel):
    url: str
    title: str
    content: str
    snippet: Optional[str] = None

class SourceSummary(BaseModel):
    url: str
    title: str
    summary: str = Field(..., description="3-5 sentence summary of the source content")
    credibility_score: int = Field(..., description="Credibility score from 0 to 10")
    credibility_explanation: str = Field(..., description="Explanation of why this score was given")

class ResearchReport(BaseModel):
    topic: str
    markdown_report: str = Field(..., description="Final Markdown report")
    summaries: List[SourceSummary]
    sources: List[SearchResult]
    refined_intent: Optional[str] = Field(default=None, description="LLM-understood user intent after query refinement")
    search_query_used: Optional[str] = Field(default=None, description="Optimized search query used by SearchAgent")
