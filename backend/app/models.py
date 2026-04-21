"""Data models"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class LegalQuery(BaseModel):
    """Legal query model"""
    query: str
    history: Optional[List[Dict[str, str]]] = None

class SearchResult(BaseModel):
    """Search result model"""
    section_id: str
    content: str
    relevance_score: float
    metadata: Optional[Dict[str, Any]] = None

class IRACAnalysis(BaseModel):
    """IRAC analysis model"""
    issue: str
    rule: str
    analysis: str
    conclusion: str
    penalties: Optional[str] = None
    next_steps: Optional[str] = None
    confidence_score: float

class LegalResponse(BaseModel):
    """Complete legal response"""
    query: str
    irac: IRACAnalysis
    search_results: List[SearchResult]
    sources: List[str]

class AddSectionRequest(BaseModel):
    """Add section request"""
    section_id: str
    content: str
    metadata: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    llm_provider: str
    rag_enabled: bool
